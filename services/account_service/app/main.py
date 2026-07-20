from fastapi import FastAPI

from app.api.routes import router
from app.core.database import Base, engine
from app.messaging.rabbit import start_user_created_consumer
from app.observability.middleware import (
    ObservabilityMiddleware,
    configure_logging,
    metrics_response,
)

configure_logging()
Base.metadata.create_all(engine)
app = FastAPI(title="Account Service", version="1.0.0")
app.add_middleware(ObservabilityMiddleware)
app.include_router(router)


@app.on_event("startup")
def startup():
    start_user_created_consumer()


@app.get("/health")
def health():
    return {"status": "ok", "service": "account-service"}


@app.get("/metrics")
def metrics():
    return metrics_response()
