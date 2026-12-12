# Using the library

The web app is built on the same library, so anything the app calculates can be scripted.

## Load structures and calculate geometry

```python
import os
from plumb.structure.loader import load_structure
from plumb.geometry import maker as gg

DATADIR = "data/"
os.makedirs(DATADIR, exist_ok=True)

structures = ["1ycs", "AF-P04637-F1-model_v6"]
measures = ["N:CA", "tau", "phi", "psi"]

pobjs = []
for pdb in structures:
    source = "alphafold" if pdb.startswith("AF-") else "ebi"
    pobjs.append(load_structure(pdb, source=source, directory=DATADIR))

gm = gg.GeometryMaker(pobjs)
df = gm.calculateGeometry(measures)
print(df.head())
```

`df` is a pandas dataframe with one row per residue and one column per measure, plus columns such as the chain, amino acid and B-factor. A measure that cannot be calculated for a residue, such as phi for the first residue, is left empty (NaN); `calculateGeometry(measures, complete=True)` keeps only residues that have every measure.

`phi`, `psi`, `omega` and `tau` are shorthands for `C-1:N:CA:C`, `N:CA:C:N+1`, `CA:C:N+1:CA+1` and `N:CA:C`, in any case; their columns take the shorthand name. The list is in `plumb.geometry.maker.SHORTHANDS`.

## Choosing the model and alternate positions

`load_structure` reads mmCIF by default (`fmt="pdb"` reads a PDB-format file). It uses model 1 and alternate position A; pass `model=` or `altloc=` to choose others. A residue without the requested letter uses the first letter it has.

```python
pobj = load_structure("1ejg", altloc="B")
print(pobj.available_models(), pobj.available_altlocs())
```

## Plot one measure against another

```python
import plotly.express as px

fig = px.scatter(df, x="phi", y="psi", color="pdb_code")
fig.show()
```

The full grammar, the columns in the dataframe and more examples are in [Measures, searches and criteria](criteria.md).
