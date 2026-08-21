from __future__ import annotations

import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler

def configure_logging(
    *,
    log_level: int = logging.INFO,
    log_directory: str | Path = "logs",
) -> None:
    """
    Configure application-wide logging.

    Call this exactly once, before constructing Application or Game.
    """
    log_directory = Path(log_directory)
    log_directory.mkdir(parents=True, exist_ok=True)

    log_path = log_directory / "beowulf.log"

    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | "
            "%(levelname)-8s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=2_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Prevent duplicate handlers if startup code is invoked more than once.
    root_logger.handlers.clear()
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    logging.getLogger(__name__).info(
        "Logging initialized: %s",
        log_path.resolve(),
    )