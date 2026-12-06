import os
from pathlib import Path

__version__ = "0.1.0"


def version():
    return __version__


# Data folder for downloaded structures; set PLUMB_DATA_DIR to change it
PLUMB_DATA_DIR = Path(os.environ.get("PLUMB_DATA_DIR", Path.home() / ".plumb" / "data"))
PLUMB_DATA_DIR.mkdir(parents=True, exist_ok=True)

# DSSP secondary structure in geometry tables; needs the mkdssp program. Off until the density release
USE_DSSP = os.environ.get("PLUMB_USE_DSSP", "0") == "1"
