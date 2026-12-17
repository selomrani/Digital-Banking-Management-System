from fastapi import FastAPI

from app.controllers.health_controller import router as health_router
from app.core.exception_handlers import register_exception_handlers


app = FastAPI(
    title="Digital Banking Management System",
    version="0.1.0",
)

register_exception_handlers(app)
app.include_router(health_router)
