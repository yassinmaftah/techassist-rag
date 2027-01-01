from fastapi import FastAPI

from app.core.config import settings
from app.core.exceptions import AppError, app_error_handler
from app.api.routes.auth import router as auth_router
from app.api.routes.query import router as query_router

app = FastAPI(title=settings.app_name)

app.add_exception_handler(AppError, app_error_handler)
app.include_router(auth_router)
app.include_router(query_router)

@app.get("/health")
def health():
    return {"status": "ok"}