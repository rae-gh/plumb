# PLUMB

https://plumb-k4qz.onrender.com/
https://fathom-227h.onrender.com/

https://dashboard.render.com/project/prj-dceo67ff3r2c73dbau6g/environment/evm-dceo67ff3r2c73dbau70


Patterns and outliers in protein geometry, from the PDB to AlphaFold.

PLUMB lets you define your own atom-level geometric measures, see how they relate to each other across many experimental or predicted structures, and find the atoms that break the pattern.

There are two ways to use it:

- **The web app**, with nothing to install: [plumb-3wcb.onrender.com](https://plumb-3wcb.onrender.com). Search by gene or the PDB, or upload your own structures, then validate, correlate and map them.
- **The Python library**, `plumb-bio`, for scripts and pipelines. It is the same code that runs the web app.

Documentation: [rae-gh.github.io/plumb](https://rae-gh.github.io/plumb/)

## Install

```bash
pip install git+https://github.com/rae-gh/plumb
```

In Python it is imported as `plumb`. It needs Python 3.8 to 3.13. It will also be on PyPI as `plumb-bio` (coming soon).

## Example

```python
from plumb.structure.loader import load_structure
from plumb.geometry import maker as gg

structures = ["1ycs", "AF-P04637-F1"]
pobjs = [load_structure(s, source="alphafold" if s.startswith("AF-") else "ebi") for s in structures]

gm = gg.GeometryMaker(pobjs)
df = gm.calculateGeometry(["phi", "psi", "N:O", "N:{O&2}[dis|2.5><3.5]"])
print(df.head())
```

This loads a crystal structure and the latest AlphaFold model of p53, and returns a pandas dataframe with one row per residue (a measure that cannot be calculated is left empty): phi, psi, the N to O distance, and the nearest backbone hydrogen bond, with the amino acid, B-factor (pLDDT for AlphaFold) and the atoms matched. Structures are downloaded once as mmCIF to `~/.plumb/data`, or to the folder in `PLUMB_DATA_DIR`.

## Writing measures

| Measure | Meaning |
|---|---|
| `N:CA` | a distance: the N to CA bond |
| `N:CA:C` or `tau` | an angle |
| `C-1:N:CA:C` or `phi` | a dihedral; `-1` and `+1` reach into the previous and next residue |
| `N[aa\|GLY]:CA` | glycines only |
| `N:{O&2}` | the nearest O at least 2 residues away |
| `N:{O&1@1}` | the 2nd nearest O in another residue |
| `SG:{SG&1}[dis\|1.5><2.5]` | disulfide bonds |
| `CA:{CA&2@i}[dis\|0.5><8]` | every CA within 8 Å: a contact map |

`phi`, `psi`, `omega` and `tau` can be used by name. The full grammar is in the [documentation](https://rae-gh.github.io/plumb/) and on the web app's Help page.

## Licence and citation

PLUMB is free and open source under the GNU General Public License v3.0 (GPL-3.0-only).

Rachel Alcraft and Mark A. Williams, Birkbeck, University of London. If you use PLUMB, please see the Citations page of the web app for how to cite it. Requests and problems: [GitHub issues](https://github.com/rae-gh/plumb/issues).
