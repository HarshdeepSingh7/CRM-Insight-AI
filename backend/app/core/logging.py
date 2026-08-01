import logging
import sys
import structlog

from app.core.config import settings


def setup_logging() -> None:
    """Configure structured logging for the application using structlog."""
    
    # Define processors shared between structlog and standard logging wrapper
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.format_exc_info,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
    ]

    if settings.APP_ENV == "production":
        # JSON formatting for production ELK/Cloudwatch pipelines
        processors = shared_processors + [
            structlog.processors.JSONRenderer()
        ]
    else:
        # High fidelity colored logging for local CLI debugging
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer(colors=True)
        ]

    structlog.configure(
        processors=processors,
        logger_factory=structlog.PrintLoggerFactory(),
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        cache_logger_on_first_use=True,
    )

    # Re-direct standard library logs through structlog processors
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,
    )
