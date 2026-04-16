from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError
import logging

logger = logging.getLogger(__name__)


def create_error_response(status_code: int, message: str, details: any = None) -> JSONResponse:
    content = {
        "success": False,
        "message": message,
        "status_code": status_code,
    }
    if details:
        content["details"] = details
    return JSONResponse(status_code=status_code, content=content)


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handles Pydantic validation errors — bad request body shapes."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    return create_error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Validation failed. Check your request data.",
        details=errors
    )


async def integrity_error_handler(request: Request, exc: IntegrityError):
    """Handles database unique constraint violations."""
    logger.error(f"Database integrity error: {exc}")
    return create_error_response(
        status_code=status.HTTP_409_CONFLICT,
        message="A conflict occurred. This record may already exist."
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """Catches any unhandled exception so we never leak stack traces."""
    logger.error(f"Unhandled exception on {request.method} {request.url}: {exc}", exc_info=True)
    return create_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="An unexpected error occurred. Please try again later."
    )