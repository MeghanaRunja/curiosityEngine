import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.errors import AIResponseError, AIUnavailableError, NotFoundError

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    """Map our own exceptions to clean JSON errors. Bodies are always {'detail': ...}."""

    @app.exception_handler(NotFoundError)
    async def handle_not_found(request: Request, exc: NotFoundError):
        return JSONResponse(
            status_code=404, content={"detail": str(exc) or "Not found"}
        )

    @app.exception_handler(AIUnavailableError)
    async def handle_ai_unavailable(request: Request, exc: AIUnavailableError):
        logger.warning("AI unavailable: %s", exc)
        return JSONResponse(
            status_code=503,
            content={
                "detail": "The AI service is unavailable right now. Please try again later."
            },
        )

    @app.exception_handler(AIResponseError)
    async def handle_ai_response(request: Request, exc: AIResponseError):
        logger.warning("AI response unusable: %s", exc)
        return JSONResponse(
            status_code=502,
            content={
                "detail": "The AI service returned an unusable response. Please try again."
            },
        )
