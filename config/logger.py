from pathlib import Path
from typing import Any


def build_logging_config(base_dir: Path, debug: bool = False) -> dict[str, Any]:
    """Build Django dictConfig logging settings for console and rotating file output."""
    min_level = "DEBUG" if debug else "INFO"
    log_dir = Path(base_dir) / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "django.log"

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "timestampthread": {
                "format": "%(asctime)s [%(threadName)-12.12s] [%(levelname)-5.5s] [%(name)-20.20s]  %(message)s",
            },
        },
        "handlers": {
            "logfile": {
                "level": min_level,
                "class": "logging.handlers.RotatingFileHandler",
                "filename": str(log_path),
                "maxBytes": 50 * 10**6,
                "backupCount": 3,
                "formatter": "timestampthread",
            },
            "console": {
                "level": min_level,
                "class": "logging.StreamHandler",
                "formatter": "timestampthread",
            },
        },
        "root": {
            "handlers": ["logfile", "console"],
            "level": min_level,
        },
        "loggers": {
            "django": {
                "handlers": ["logfile", "console"],
                "level": "INFO",
                "propagate": False,
            },
            "apps": {
                "handlers": ["logfile", "console"],
                "level": min_level,
                "propagate": False,
            },
            "custom": {
                "handlers": ["logfile", "console"],
                "level": min_level,
                "propagate": False,
            },
        },
    }
