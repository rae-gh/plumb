# 2026-12-12	ralcraft	Removed USE_DSSP until DSSP returns
import os
from pathlib import Path

__version__ = "0.1.0"


def version():
    return __version__


# Data folder for downloaded structures; set PLUMB_DATA_DIR to change it
PLUMB_DATA_DIR = Path(os.environ.get("PLUMB_DATA_DIR", Path.home() / ".plumb" / "data"))
PLUMB_DATA_DIR.mkdir(parents=True, exist_ok=True)
