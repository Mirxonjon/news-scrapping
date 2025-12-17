import sys
from loguru import logger as _logger
from config.settings import LOG_LEVEL

# Configure console logging only, level via env
_logger.remove()
_logger.add(
    sys.stderr,
    level=LOG_LEVEL,
    backtrace=False,
    diagnose=False,
    enqueue=False,
    format="[{time:YYYY-MM-DD HH:mm:ss}] {level:<8} {name}:{function}:{line} - {message}",
)

logger = _logger
