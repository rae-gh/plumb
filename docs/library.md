# Using the library

The web app is built on the same library, so anything the app calculates can be scripted.

## Load structures and calculate geometry

```python
import os
from plumb.geom import pdbloader as pl
from plumb.geom import pdbgeometry as pg

DATADIR = "data/"
os.makedirs(DATADIR, exist_ok=True)

structures = ["1ycs", "AF-P04637-F1-model_v6"]
measures = ["N:CA", "N:CA:C", "C-1:N:CA:C", "N:CA:C:N+1"]

pobjs = []
for pdb in structures:
    source = "alphafold" if pdb.startswith("AF-") else "ebi"
    pla = pl.PdbLoader(pdb, DATADIR, cif=False, source=source)
    pobjs.append(pla.load_pdb())

gm = pg.GeometryMaker(pobjs)
df = gm.calculateGeometry(measures)
print(df.head())
```

`df` is a pandas dataframe with one row per residue and one column per measure, plus columns such as the amino acid and B-factor.

## Plot one measure against another

```python
import plotly.express as px

fig = px.scatter(df, x="C-1:N:CA:C", y="N:CA:C:N+1", color="pdb_code")
fig.show()
```

!!! note "To write"
    The query grammar in full, the columns in the dataframe, and more examples.
