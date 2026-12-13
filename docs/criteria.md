# Measures, searches and criteria

PLUMB describes every geometric measure in one short line of text. The same line works in the web app and in the Python library:

```python
gm.calculateGeometry(["N:CA:C", "N:{O&2}[dis|2.5><3.5]"])
```

A line is made of up to four **atoms** separated by colons. Each atom can be a plain atom name, a **search** for an atom, and can carry **criteria** in square brackets. This page explains each part, then how the results are put together, and what PLUMB reads from a structure file.

Every example on this page has been run against PLUMB on crambin (1CRN) and 1YCS.

## Measures

Two atoms give a distance in Å, three an angle and four a dihedral, both in degrees. The angle is at the middle atom.

| Measure | Gives |
|---|---|
| `N:CA` | the N to CA bond length |
| `N:CA:C` | the angle at CA, tau |
| `CA:C:O` | the angle at C |
| `N:CA:C:N+1` | the dihedral psi |

Every measure is calculated **once for each residue**: the first atom is in that residue, and so is every plain atom after it, unless it has an offset. Each atom is found from the atom before it: after a search, plain atoms and offsets are in the residue of the atom the search found.

### Neighbouring residues

`+n` and `-n` move to the residue n further along or back in the same chain, counting residues in the sequence. Residues with insertion codes, such as 52A, are counted, and a gap where residues were not modelled is not bridged.

| Measure | Gives |
|---|---|
| `C-1:N:CA:C` | phi, from the previous residue's C |
| `C:N+1` | the peptide bond to the next residue |
| `CA-1:CA:CA+1` | the angle between three consecutive CA atoms |
| `CA:CA+2` | the CA to CA distance two residues along |

If there is no such residue, for example at a chain end or a gap, the measure is left empty for that residue.

### Names for common measures

These names can be used in place of the atoms, in any case. The column in the results takes the name.

| Name | Measure |
|---|---|
| `phi` | `C-1:N:CA:C` |
| `psi` | `N:CA:C:N+1` |
| `omega` | `CA:C:N+1:CA+1` |
| `tau` | `N:CA:C` |

### Distances within a group of atoms

For three or four atoms, a prefix gives a distance instead of the angle or dihedral:

| Measure | Gives |
|---|---|
| `MINDIS|N:CA:C:O` | the shortest distance between any two of the atoms |
| `MAXDIS|CA-1:CA:CA+1` | the longest distance between any two of the atoms |
| `SUMDIS|N:CA:C` | the sum of all the distances between them |

## Searches

A plain atom is always in a fixed residue. A **search** finds the atom instead, anywhere in the structure, as the one nearest to the atom before it: in any chain, ligand or water. A search never finds an atom already in the measure.

| Search | Finds |
|---|---|
| `N:{O}` | the nearest atom named O |
| `N:{O,N}` | the nearest atom named O or N |
| `N:(O)` | the nearest oxygen of any kind: backbone, side chain, water or ligand |
| `N:(O,N)` | the nearest oxygen or nitrogen |

Curly brackets search by **atom name**; round brackets search by **element**. Inside round brackets give only elements, e.g. `(O,N)`; `{(O),(N)}` finds nothing.

### Skipping nearby residues: `&`

Without it, a search includes the residue of the atom before it, but never an atom already in the measure: `N:{N}` finds the nearest other N. `&k` keeps only atoms at least k residues away along the same chain, counted from the atom before it. Atoms in another chain, a ligand or a water always count as far enough away.

| Search | Finds |
|---|---|
| `N:{O&1}` | the nearest O in any other residue |
| `N:{O&2}` | the nearest O at least two residues away, skipping the neighbours |

### Which match: `@`

| Search | Finds |
|---|---|
| `N:{O&1}` | the nearest |
| `N:{O&1@1}` | the 2nd nearest (counting starts at 0) |
| `N:{O&1@2}` | the 3rd nearest |
| `CA:{CA&3@i}[dis|<6]` | every match, each on its own row; in the middle of a measure, each match continues the measure on its own row |

`@i` takes every match, so give it a distance range or it returns every atom of that name in the structure.

!!! warning "Write `&` before `@`"
    `{O&1@1}` works; `{O@1&1}` stops with an error.

## Criteria

Criteria in square brackets restrict an atom. Separate several with commas: `N:{O&2}[dis|2.5><3.5,aa|20]`.

| Criterion | Keeps |
|---|---|
| `aa|GLY` | atoms in glycine |
| `aa|20` | atoms in the 20 standard amino acids, so no water or ligands |
| `~aa|HOH` | atoms in anything but water |
| `dis|2.5><3.5` | a distance from 2.5 to 3.5 Å from the atom before it |
| `dis|<3.5`, `dis|>3.5` | a distance up to, or from, 3.5 Å |
| `dis|2.5<>3.5` | a distance outside 2.5 to 3.5 Å |
| `rid|>3` | atoms at least 3 residues away along the chain; another chain always counts |
| `rid|1><3` | atoms 1 to 3 residues away along the chain |
| `occ|<0.5` | atoms with occupancy up to 0.5 |

`rid`, `dis` and `occ` all take the same limits: `a><b` between, `a<>b` outside, `<a` up to, `>a` from, and `=a` or just `a` equal to. All the limits include their end values. A criterion without `|`, such as `dis<3`, stops with an error.

Where criteria apply:

- **On a search**, they choose among the candidates, before the nearest is taken. `N:{O&2}[dis|2.5><3.5]` gives the nearest O that is between 2.5 and 3.5 Å; residues with none have no value.
- **On the first atom**, they choose which residues are measured: `N[aa|PRO]:CA` measures prolines only.
- **On a plain second atom** of a distance, they restrict that atom: `CB[aa|20]:CG`.

## Examples

| Line | Finds |
|---|---|
| `N:{O&2}[dis|2.5><3.5]` | backbone hydrogen bonds: each N's nearest O at least two residues away, within bonding distance |
| `O:{N&2@i}[dis|2.5><3.5]` | the same bonds seen from the O, every N in range, so bifurcated bonds show |
| `N:{O&1@1}` | the 2nd nearest O to each N: the competing acceptor |
| `SG:{SG&1}[dis|1.5><2.5]` | disulfide bonds |
| `(N):(O&1)[dis|2.5><3.2]` | every nitrogen, backbone and side chain, with an oxygen in hydrogen-bonding range |
| `NZ:(O&1)[dis|2.5><3.2]` | lysine NZ to any oxygen, including water |
| `N:(O&1)[dis|2.5><3.2,aa|HOH]` | backbone N to a water |
| `CA:{CA&2@i}[dis|0.5><8]` | every CA within 8 Å, two or more residues away: a contact map |
| `N:{O&2}[dis|2.5><3.5]:C` | the angle at the acceptor O of a backbone hydrogen bond, N…O=C, with the C bonded to that O |
| `N[aa|PRO]:CA` | the N to CA bond in prolines |

## How the results are put together

**One row per residue,** with one column per measure, plus the residue's structure, chain, amino acid, number and insertion code, its alternate positions (`altlocs`, such as `A:PRO,B:SER`, empty if it has only one), the alternate positions the row covers (`covers`, such as `B` or `ABC`, empty if the structure has none), its secondary structure (`dssp`: `H` helix, `E` strand, `-` other, from a simplified DSSP, PyDSSP by Shintaro Minami; empty for ligands, waters and residues missing a backbone atom), and for each measure the atoms used (`info_`), their average B-factor (`bf_`; pLDDT for AlphaFold models) and average occupancy (`occ_`).

**More than one row per residue** when the line allows it:

- `@i` gives a row for every match.
- A first atom given as an element, such as `(N)`, gives a row for every nitrogen in the residue.
- A residue with alternate positions gives a row for each position its atoms differ in, labelled by `covers`.

**Several measures together** keep every residue that has at least one of them; a measure that cannot be calculated is left empty. Adding `N:{O&2}[dis|2.5><3.5]` to phi keeps the residues without a hydrogen bond, with that column empty. Residues with no measure at all are left out, so `N[aa|PRO]:CA` still gives prolines only. In the library, `calculateGeometry(measures, complete=True)` keeps only residues that have every measure. If one measure gives several rows for a residue, the other measures are repeated on each. Only one measure in a request can give several rows: one with `@i`, or whose first atom is a list or an element such as `{O,N}` or `(N)`. Asking for two stops with an error; calculate them separately, or chain them into one measure.

## What PLUMB reads from a structure

- **Format:** mmCIF by default. PDB-format files can be uploaded or read with `fmt="pdb"`.
- **Models:** model 1. In the library, `model=` chooses another.
- **Alternate positions:** all of them. Each atom covers the positions it stands for: a shared atom covers every letter in the structure, a lettered atom its own letter, and a residue's first letter also the letters that residue lacks. A measure only joins atoms whose covers overlap, so an A atom is never joined to a B atom, and its row's `covers` column gives the positions it holds for. In the app, the Locations popup filters rows by these letters. `res.atoms` keeps a single position per residue (A, or the residue's first letter; `altloc=` chooses another) for DSSP and superposition. The `altlocs` column lists what each residue had, such as `A:PRO,B:SER`.
- **Two residue types at one position:** the one with the chosen letter is used; otherwise the first in the file.
- **Occupancy:** atoms are used whatever their occupancy. The `occ_` columns give it, and the `occ` criterion selects on it.
- **Insertion codes:** residues such as 52A are included. `rid` stays the number, 52, and the `icode` column gives the letter.
- **Chains:** `+1` and `-1` stay in one chain; searches cross chains.
- **Water and ligands** are included. Use `aa|20` to leave them out.
- **Elements** are read from the structure file, so iron is `(FE)`, selenium `(SE)` and sodium `(NA)`. A calcium ion is named CA, so `{CA}` can find calcium; add `aa|20` to avoid it.
