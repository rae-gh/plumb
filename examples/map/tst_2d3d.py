#! /usr/bin/env python
# 2026-12-12	ralcraft	Structure from stru loader
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)

import sys
from pathlib import Path
import sys
DATADIR = str(Path(__file__).resolve().parent.parent.parent )+ "/data/"
CODEDIR = str(Path(__file__).resolve().parent.parent.parent )+ ""
sys.path.append(CODEDIR)

from plumb.structure.loader import load_structure
from plumb.density import mapsmanager as mman

pdb = "6eex"
print(pdb,DATADIR)

mman.MapsManager().set_dir(DATADIR)

print("Loading",pdb)
po = load_structure(pdb, fmt="pdb", directory=DATADIR)









