from fastapi import FastAPI

from app.api.routes import router
from app.core.database import Base, engine
from app.observability.middleware import (
    ObservabilityMiddleware,
    configure_logging,
    metrics_response,
)

configure_logging()
Base.metadata.create_all(engine)
app = FastAPI(title="User Service", version="1.0.0")
app.add_middleware(ObservabilityMiddleware)
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "user-service"}


@app.get("/metrics")
def metrics():
    return metrics_response()
