"""
All file and folder locations used by the app.

Paths are built from the location of this file instead of the current working
directory, so `python3 app.py` works from the project folder, and
`python3 path/to/app.py` works from anywhere else. pathlib also takes care of
the "/" vs "\\" difference between macOS/Linux and Windows.
"""

from pathlib import Path

# The project root: the folder that holds app.py, config.yaml, data/ and misc/.
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MISC_DIR = BASE_DIR / "misc"
LOG_DIR = BASE_DIR / "logs"

CONFIG_FILE = BASE_DIR / "config.yaml"
ANIME_INFO_FILE = DATA_DIR / "anime_info_processed.csv"
ANIME_REC_FILE = DATA_DIR / "anime_rec_processed.csv"

# The user's favorites. Kept in the project root, where it was before.
FAVORITES_FILE = BASE_DIR / "saved_titles.csv"

LOG_FILE = LOG_DIR / "myanimeterminal.log"


def misc(filename: str) -> Path:
    """Returns the full path of an image inside misc/."""
    return MISC_DIR / filename

if not ANIME_INFO_FILE.exists() or not ANIME_REC_FILE.exists():
    from data.data_processing import main as data_processing
    data_processing()

