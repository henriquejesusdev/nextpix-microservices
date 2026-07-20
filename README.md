# NextPix — Microserviços Python com Poetry

Projeto de portfólio que simula um banco digital com cadastro de usuários, autenticação, contas, saldo, transferências PIX e consulta de movimentações.

> **Atenção:** este é um projeto educacional. Ele não se conecta ao Banco Central, DICT, SPI ou dinheiro real.

## Funcionalidades

- Cadastro de usuário com nome, e-mail, senha e chave PIX.
- Login e autenticação usando JWT.
- Senha protegida com hash Argon2.
- Criação automática de conta para o usuário.
- Consulta de saldo.
- Depósito fictício para demonstração.
- Transferência PIX para outro usuário.
- Consulta do histórico de transferências.
- Proteção contra transferências duplicadas com `Idempotency-Key`.
- Testes unitários e de integração.
- Docker Compose e pipeline de CI no GitHub Actions.
- Dependências e ambientes virtuais gerenciados pelo Poetry.

## Arquitetura de microserviços

```text
Cliente
   |
   +--> user-service:8001
   |      cadastro, login e JWT
   |
   +--> account-service:8002
   |      contas, saldo, débito e crédito
   |
   +--> pix-service:8003
          transferências e histórico PIX
```

Cada serviço possui sua própria responsabilidade e seu próprio banco PostgreSQL:

- **user-service:** usuários e autenticação.
- **account-service:** contas e movimentações financeiras.
- **pix-service:** transferências PIX e histórico.

O isolamento dos bancos evita que um serviço acesse diretamente as tabelas de outro. A comunicação acontece por APIs HTTP.

## Tecnologias

- Python 3.14
- Poetry 2
- FastAPI
- SQLAlchemy 2
- PostgreSQL
- Pydantic
- JWT
- Argon2
- HTTPX
- Pytest e Pytest-Cov
- Ruff
- Docker e Docker Compose
- GitHub Actions

## Estrutura

```text
nextpix-microservices/
├── .github/workflows/ci.yml
├── services/
│   ├── user_service/
│   │   ├── app/
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   ├── account_service/
│   │   ├── app/
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   └── pix_service/
│       ├── app/
│       ├── tests/
│       ├── Dockerfile
│       └── pyproject.toml
├── docker-compose.yml
├── Makefile
├── .env.example
├── .gitignore
└── README.md
```

Dentro de cada `app/`, a base principal segue este padrão:

```text
app/
├── api/
├── core/
├── models/
├── observability/
├── repositories/
├── schemas/
├── services/
├── main.py
└── __init__.py
```

Serviços que publicam ou consomem eventos também possuem `messaging/`.

## Instalar o Poetry

No Windows PowerShell:

```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
```

Depois, feche e abra o terminal e valide:

```bash
poetry --version
```

Também é possível instalar com `pipx`:

```bash
pipx install poetry
```

## Instalar as dependências

Cada microserviço é um projeto Poetry independente. Na raiz do repositório, execute:

```bash
make install
```

Ou instale um serviço manualmente:

```bash
cd services/user_service
poetry install --no-root
```

No primeiro `poetry install`, o Poetry criará o arquivo `poetry.lock`. Esse arquivo deve ser versionado no GitHub para garantir versões reproduzíveis.

## Executar localmente sem Docker

Primeiro, configure as variáveis de ambiente e tenha os bancos disponíveis. Depois, abra um terminal para cada serviço.

### User Service

```bash
cd services/user_service
poetry run uvicorn app.main:app --reload --port 8001
```

### Account Service

```bash
cd services/account_service
poetry run uvicorn app.main:app --reload --port 8002
```

### PIX Service

```bash
cd services/pix_service
poetry run uvicorn app.main:app --reload --port 8003
```

## Executar com Docker

```bash
cp .env.example .env
docker compose up --build
```

No Windows, você pode copiar o arquivo manualmente ou executar:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Swagger:

- Usuários: `http://localhost:8001/docs`
- Contas: `http://localhost:8002/docs`
- PIX: `http://localhost:8003/docs`
- RabbitMQ Management: `http://localhost:15672` (`guest` / `guest`)

## Mensageria, Admin e Observabilidade

O cadastro de usuario agora publica um evento RabbitMQ `user.created`. O `account-service` consome esse evento e cria a conta automaticamente, sem chamada HTTP direta do `user-service`.

O login usa JWT com role:

- `USER`: usuario comum.
- `ADMIN`: pode listar usuarios em `GET /users`.

Para criar um admin:

```bash
curl -X POST http://localhost:8001/users/admin \
  -H "Content-Type: application/json" \
  -H "X-Internal-Key: nextpix-local-internal-key" \
  -d '{"name":"Admin","email":"admin@email.com","password":"Senha@123","pix_key":"admin@email.com"}'
```

Depois faca login com o admin e liste usuarios:

```bash
curl http://localhost:8001/users \
  -H "Authorization: Bearer TOKEN_ADMIN"
```

Cada servico expoe:

- `/health`
- `/metrics`

Os logs incluem eventos de negocio e correlacao por `X-Request-Id`. Se o header nao for enviado, o servico gera um UUID e devolve o mesmo header na resposta. O `pix-service` propaga esse header na chamada interna para o `account-service`.

## Exemplo de uso

### 1. Cadastrar dois usuários

```bash
curl -X POST http://localhost:8001/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Ana","email":"ana@email.com","password":"Senha@123","pix_key":"ana@email.com"}'

curl -X POST http://localhost:8001/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Bruno","email":"bruno@email.com","password":"Senha@123","pix_key":"bruno@email.com"}'
```

### 2. Fazer login

```bash
curl -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ana@email.com","password":"Senha@123"}'
```

Copie o `access_token` retornado.

### 3. Adicionar saldo fictício

```bash
curl -X POST http://localhost:8002/accounts/deposit \
  -H "Authorization: Bearer SEU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"amount":"500.00"}'
```

### 4. Realizar um PIX

```bash
curl -X POST http://localhost:8003/pix \
  -H "Authorization: Bearer SEU_TOKEN" \
  -H "Idempotency-Key: pix-ana-bruno-001" \
  -H "Content-Type: application/json" \
  -d '{"destination_pix_key":"bruno@email.com","amount":"75.50","description":"Almoço"}'
```

### 5. Consultar o histórico

```bash
curl http://localhost:8003/pix/history \
  -H "Authorization: Bearer SEU_TOKEN"
```

## Testes

Executar todos os testes:

```bash
make test
```

Executar os testes de um serviço:

```bash
cd services/user_service
poetry run pytest -q
```

Executar com cobertura:

```bash
make coverage
```

Executar somente os testes unitários:

```bash
poetry run pytest tests/unit -q
```

Executar somente os testes de integração:

```bash
poetry run pytest tests/integration -q
```

## Qualidade do código

```bash
make lint
make format
```

Comandos individuais:

```bash
poetry run ruff check .
poetry run ruff format .
```

## CI/CD no GitHub

O arquivo `.github/workflows/ci.yml` executa automaticamente:

1. checkout do código;
2. configuração do Python 3.14;
3. instalação do Poetry;
4. instalação das dependências de cada microserviço;
5. análise do código com Ruff;
6. testes com cobertura;
7. build das imagens Docker.

O pipeline é executado em pushes nas branches `main` e `develop` e em pull requests.

## Publicar no GitHub

```bash
git init
git add .
git commit -m "feat: adiciona NextPix em microserviços com Poetry"
git branch -M main
git remote add origin URL_DO_SEU_REPOSITORIO
git push -u origin main
```

Depois do primeiro `poetry install` em cada serviço, adicione também os arquivos `poetry.lock`:

```bash
git add services/*/poetry.lock
git commit -m "build: adiciona arquivos de lock do Poetry"
git push
```

## Decisões técnicas

- Valores monetários usam `Decimal`, evitando erros de precisão do `float`.
- A senha nunca é armazenada em texto puro.
- O JWT identifica o usuário autenticado.
- O `Idempotency-Key` evita processar o mesmo PIX mais de uma vez.
- A comunicação entre serviços usa uma chave interna apenas para fins educacionais.
- Cada serviço controla seu próprio banco de dados.
- O Poetry separa dependências principais e dependências de desenvolvimento.

## Melhorias futuras

- API Gateway.
- Alembic para migrations.
- RabbitMQ ou Kafka.
- Padrão Outbox.
- OpenTelemetry.
- Prometheus e Grafana.
- Refresh token.
- Rate limiting.
- Serviço antifraude.
- Testes end-to-end executados pelo Docker Compose.
- Publicação automática de imagens no GitHub Container Registry.
