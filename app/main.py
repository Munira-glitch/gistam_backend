from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes.auth_routes import router as auth_router
from app.routes.user_routes import router as user_router
from app.routes.gist_routes import router as gist_router
from app.routes.follow_routes import router as follow_router
from app.routes.love_routes import router as love_router
from app.routes.bookmark_routes import router as bookmark_router
from app.routes.comment_routes import router as comment_router
from app.routes.explore_routes import router as explore_router
from app.routes.settings_routes import router as settings_router
from app.routes.notification_routes import router as notification_router

from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError
from app.utils.exceptions import (
    validation_exception_handler,
    integrity_error_handler,
    generic_exception_handler
)
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from app.middleware.rate_limit import limiter, rate_limit_exceeded_handler
from app.utils.logger import logger






API_PREFIX = "/api/v1"

#origins = [
 #   "http://localhost:3000",  
#]
origins = settings.ALLOWED_ORIGINS.split(",")

app = FastAPI(
    title=settings.APP_NAME,
    description="Nigerian microblogging platform API",
    version="1.0.0",
)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(IntegrityError, integrity_error_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter

app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

app.add_middleware(SlowAPIMiddleware)

app.include_router(auth_router, prefix="/api/v1")

app.include_router(user_router, prefix="/api/v1")

app.include_router(gist_router, prefix="/api/v1")

app.include_router(follow_router, prefix="/api/v1")

app.include_router(love_router, prefix=API_PREFIX)

app.include_router(bookmark_router, prefix="/api/v1")

app.include_router(comment_router, prefix="/api/v1")

app.include_router(explore_router, prefix="/api/v1")

app.include_router(settings_router, prefix=API_PREFIX)

app.include_router(notification_router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    logger.info(f"🚀 {settings.APP_NAME} API starting up in {settings.APP_ENV} mode")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info(f"👋 {settings.APP_NAME} API shutting down")


@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.APP_NAME} API 🇳🇬"}

@app.get("/health")
async def health():
    return {"status": "ok"}
 