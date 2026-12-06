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

Every measure is calculated **once for each residue**: the first atom is in that residue, and so is every plain atom after it, unless it has an offset.

### Neighbouring residues

`+n` and `-n` move to the residue n further along or back, by residue number.

| Measure | Gives |
|---|---|
| `C-1:N:CA:C` | phi, from the previous residue's C |
| `C:N+1` | the peptide bond to the next residue |
| `CA-1:CA:CA+1` | the angle between three consecutive CA atoms |
| `CA:CA+2` | the CA to CA distance two residues along |

If the residue with that number does not exist, for example at a chain end or a gap in the numbering, the measure is skipped for that residue.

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

A plain atom is always in a fixed residue. A **search** finds the atom instead, anywhere in the same chain, as the one nearest to the atom before it.

| Search | Finds |
|---|---|
| `N:{O}` | the nearest atom named O |
| `N:{O,N}` | the nearest atom named O or N |
| `N:(O)` | the nearest oxygen of any kind: backbone, side chain, water or ligand |
| `N:(O,N)` | the nearest oxygen or nitrogen |

Curly brackets search by **atom name**; round brackets search by **element**. Inside round brackets give only elements, e.g. `(O,N)`; `{(O),(N)}` finds nothing.

### Skipping nearby residues: `&`

Without it, a search includes the atom's own residue, and the atom itself if it matches: `N:{N}` finds the N itself, at 0 Å. `&k` keeps only atoms at least k residues away.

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
| `CA:{CA&3@i}[dis|<6]` | every match, each on its own row |

`@i` takes every match, so give it a distance range or it returns every atom of that name in the chain.

!!! warning "Write `&` before `@`"
    `{O&1@1}` works; `{O@1&1}` stops with an error.

## Criteria

Criteria in square brackets restrict an atom. Separate several with commas: `N:{O&2}[dis|2.5><3.5,aa|20]`.

| Criterion | Keeps |
|---|---|
| `aa|GLY` | atoms in glycine |
| `aa|20` | atoms in the 20 standard amino acids, so no water or ligands |
| `~aa|HOH` | atoms in anything but water |
| `dis|2.5><3.5` | a distance from 2.5 to 3.5 Å |
| `dis|<3.5`, `dis|>3.5` | a distance up to, or from, 3.5 Å |
| `dis|2.5<>3.5` | a distance outside 2.5 to 3.5 Å |
| `rid|>3` | atoms at least 3 residue numbers away |
| `rid|1><3` | atoms 1 to 3 residue numbers away |

All the limits include their end values.

Where criteria apply:

- **On a search**, they choose among the candidates, before the nearest is taken. `N:{O&2}[dis|2.5><3.5]` gives the nearest O that is between 2.5 and 3.5 Å; residues with none are left out.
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
| `N[aa|PRO]:CA` | the N to CA bond in prolines |

## How the results are put together

**One row per residue,** with one column per measure, plus the residue's structure, chain, amino acid and number, and for each measure the atoms used (`info_`), their average B-factor (`bf_`; pLDDT for AlphaFold models) and average occupancy (`occ_`).

**More than one row per residue** when the line allows it:

- `@i` gives a row for every match.
- A first atom given as an element, such as `(N)`, gives a row for every nitrogen in the residue.

**Several measures together** keep only residues that have every measure. Adding `N:{O&2}[dis|2.5><3.5]` to phi drops the residues without a hydrogen bond. If one measure gives several rows for a residue, the other measures are repeated on each, so keep `@i` searches on their own.

## What PLUMB reads from a structure

Knowing what is left out explains most surprises:

- **Partial occupancy and alternative positions:** atoms with occupancy below 1, or with alternative locations, are not used, in measures or as search candidates. Their residue is still there, without them. In high-resolution structures this can remove whole side chains, ions or ligands.
- **Insertion codes:** residues with an insertion code (such as 52A) are left out.
- **NMR ensembles:** only the last model is used.
- **Chains:** searches look only in the same chain, so contacts between chains are not found.
- **Water and ligands** are included, in the chain they are filed under. Use `aa|20` to leave them out.
- **Elements** are taken from the first letter of the atom name, not the element column. So iron (FE) is `F`, selenium (SE) is `S`, and a sodium ion named NA is `N`. A calcium ion is also named CA, so `{CA}` can find calcium; add `aa|20` to avoid it.

## Things that do not work as you might expect

- **A distance criterion on an angle or dihedral** removes every row. Put `dis` on a search inside the measure instead.
- **On an angle or dihedral, criteria on the last atom apply to every atom.** `CA:C:N+1[aa|ILE]` keeps only residues where all three atoms are in isoleucine. To restrict one residue, put the criterion on an earlier atom.
- **Plain atoms after a search** are still in the first atom's residue. `N:{O&2}:C` is the angle at the O between the N and the C of the N's own residue, not the C bonded to the O.
- **`occ`** criteria have no effect, because atoms with occupancy below 1 are already left out.
