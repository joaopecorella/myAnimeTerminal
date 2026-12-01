"""
Logging for myAnimeTerminal.

After `setup_logging()` runs:

* Messages are printed in the terminal you started the app from.
* The same messages, with more detail (DEBUG level), go to logs/myanimeterminal.log.
  The file rotates at about 1 MB and keeps 3 old copies (.log.1, .log.2, .log.3).
* Any uncaught exception, whether in the main program, a background thread or a
  Tk callback (button click, double-click, after() timer), is written with its
  full traceback instead of disappearing.

Use it in any module with:

    import logging
    logger = logging.getLogger(__name__)
    logger.info("something happened")
"""

import logging
import sys
import threading
from logging.handlers import RotatingFileHandler

from .paths import LOG_DIR, LOG_FILE

logger = logging.getLogger("anime_terminal")

_FILE_FORMAT = "%(asctime)s %(levelname)-8s [%(threadName)s] %(name)s: %(message)s"
_CONSOLE_FORMAT = "%(asctime)s %(levelname)-8s %(name)s: %(message)s"


def setup_logging(debug: bool = False) -> None:
    """
    Sends log messages to the terminal and to logs/myanimeterminal.log.

    Args:
        debug (bool): If True, the terminal also shows DEBUG messages.
            The log file always gets DEBUG messages.
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    # Avoid duplicated lines if setup_logging() is called twice.
    for handler in list(root.handlers):
        root.removeHandler(handler)

    console = logging.StreamHandler(sys.stderr)
    console.setLevel(logging.DEBUG if debug else logging.INFO)
    console.setFormatter(logging.Formatter(_CONSOLE_FORMAT, datefmt="%H:%M:%S"))
    root.addHandler(console)

    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(_FILE_FORMAT))
    root.addHandler(file_handler)

    # Third-party libraries are chatty at DEBUG level.
    for noisy in ("PIL", "urllib3", "requests"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    install_exception_hooks()
    logger.info("Logging started. Log file: %s", LOG_FILE)


def install_exception_hooks() -> None:
    """Logs uncaught exceptions from the main program and from threads."""

    def handle_exception(exc_type, exc_value, exc_tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))

    def handle_thread_exception(args):
        if issubclass(args.exc_type, SystemExit):
            return
        thread_name = args.thread.name if args.thread else "unknown thread"
        logger.error("Uncaught exception in thread %s", thread_name,
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    sys.excepthook = handle_exception
    threading.excepthook = handle_thread_exception


def log_tk_callback_exception(exc_type, exc_value, exc_tb) -> None:
    """
    Used as Tk's report_callback_exception (see main_window.py). Tk calls it when a
    button command, an event binding or an after() timer raises an exception.
    """
    logger.error("Exception in Tk callback", exc_info=(exc_type, exc_value, exc_tb))
