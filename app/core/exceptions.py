from fastapi import Request
from fastapi.responses import JSONResponse


class AppError(Exception):

    def __init__(
        self,
        status_code: int,
        message: str,
        headers: dict[str, str] | None = None
    ):
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.headers = headers


async def app_error_handler(
    request: Request,
    exc: AppError
):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
        headers=exc.headers
    )