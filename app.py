"""
myAnimeTerminal: start the app from here.

    python3 app.py            normal run
    python3 app.py --debug    also show DEBUG messages in the terminal

Messages appear in the terminal and are saved in logs/myanimeterminal.log.
The code itself lives in the anime_terminal/ folder (see anime_terminal/__init__.py).
"""

import argparse
import logging

from anime_terminal.log_setup import setup_logging

logger = logging.getLogger("anime_terminal")


def main():
    parser = argparse.ArgumentParser(description="myAnimeTerminal")
    parser.add_argument("--debug", action="store_true", help="show DEBUG messages in the terminal")
    args = parser.parse_args()

    setup_logging(debug=args.debug)

    try:
        # Imported here so an error while importing (missing package, typo) is logged too.
        from anime_terminal.main_window import AnimeApp
        app = AnimeApp()
    except Exception:
        logger.critical("The app could not start", exc_info=True)
        raise SystemExit(1)

    app.mainloop()
    logger.info("App closed")


if __name__ == "__main__":
    main()
