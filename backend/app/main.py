import time
import uuid
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.presentation.api.v1.router import api_router
from app.shared.config.settings import settings
from app.shared.logging.logger import setup_logging
from app.core.exceptions import register_exception_handlers

# Initialize structured logging
setup_logging()
logger = structlog.get_logger()

# Rate Limiter
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT_DEFAULT])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    logger.info("crm_insight_starting", env=settings.APP_ENV)
    yield
    logger.info("crm_insight_shutdown")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise-grade AI-powered CRM Analytics Platform API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Rate limiter state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
allowed_origins = [
    origin.strip()
    for origin in settings.CORS_ORIGINS.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_correlation_id_and_metrics(request: Request, call_next) -> Response:
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id=request_id)
    start_time = time.perf_counter()
    logger.info("request_started", path=request.url.path, method=request.method)
    response: Response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{process_time:.4f}s"
    logger.info(
        "request_finished",
        path=request.url.path,
        method=request.method,
        status_code=response.status_code,
        duration_ms=int(process_time * 1000)
    )
    return response


register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_V1_STR)
