import os
import structlog
import logging
import sys
from dotenv import load_dotenv

load_dotenv()

def setup_logging():
    """Configure structlog for structured JSON logging."""
    # Detect if running in a container/production
    is_production = os.getenv("ENV", "DEV") == "PROD"

    # Choose formatters based on environment
    if is_production:
        processors = [
            structlog.processors.TimeStamper(fmt="iso"),  # Add timestamp
            structlog.processors.JSONRenderer()  # Output as JSON (for structured logging)
        ]
    else:
        processors = [
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(colors=True)  # Pretty-print logs in development mode
        ]

    structlog.configure(
        processors=processors,
        context_class=dict,  # Store logs in a dictionary
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Configure standard logging (for compatibility)
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,  # Change to DEBUG for more verbosity
    )

setup_logging()
logger = structlog.get_logger()
