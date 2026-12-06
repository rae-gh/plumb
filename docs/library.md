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
measures = ["N:CA", "tau", "phi", "psi"]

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

`phi`, `psi`, `omega` and `tau` are shorthands for `C-1:N:CA:C`, `N:CA:C:N+1`, `CA:C:N+1:CA+1` and `N:CA:C`, in any case; their columns take the shorthand name. The list is in `plumb.geom.pdbgeometry.SHORTHANDS`.

## Plot one measure against another

```python
import plotly.express as px

fig = px.scatter(df, x="phi", y="psi", color="pdb_code")
fig.show()
```

The full grammar, the columns in the dataframe and more examples are in [Measures, searches and criteria](criteria.md).
