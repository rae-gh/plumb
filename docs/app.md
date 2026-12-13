# Using the web app

Open [plumb-3wcb.onrender.com](https://plumb-3wcb.onrender.com). No login or installation is needed.

## Pages

| Page | What it does |
|---|---|
| Structure Choice | Choose the structures to analyse: search by gene, search the PDB, or upload your own |
| Ramachandran | Phi against psi over the Lovell et al. contours |
| Engh & Huber | Compare bond lengths and angles with Engh and Huber ideal values |
| Correlations | Plot any geometric measure against any other; measures can be typed, picked, built by clicking atoms, or found by a search |
| Atom Map | Every atom of a structure in 3D, coloured by B-factor (pLDDT for AlphaFold models), amino acid, element and more |
| Contact Map | Every pair of atoms within a distance: residue contacts, hydrogen-bond networks, metal sites; as a map or a plot |
| Citations | References for PLUMB and the data and services it uses |
| Help | Privacy, the query grammar, with examples |

The analysis pages appear in the sidebar once you have chosen at least one structure.

## Choosing structures

Your chosen structures are listed in the sidebar under **Structures**, and every analysis page uses that list. Add to it on the Structure Choice page:

- **Search by gene:** enter a gene name and taxon (human is 9606) and tick the AlphaFold models and PDB entries you want. Unreviewed UniProt entries are optional.
- **Search PDB:** choose X-ray, EM or NMR and a resolution limit, and tick the entries you want. Only entries with at least one protein chain are listed.
- **Upload:** add your own PDB or mmCIF files. They stay in memory for your session only and are never saved or shared.

Or press **Edit** in the sidebar and type PDB codes (e.g. `1ycs`) or AlphaFold models one per line. An AlphaFold model without a version, e.g. `AF-P04637-F1`, gets the latest version.

## Writing a measure

Two, three or four atoms give a distance, angle or dihedral:

| Measure | Meaning |
|---|---|
| `N:CA` | N to CA bond length |
| `N:CA:C` | tau angle |
| `C-1:N:CA:C` | phi dihedral (`-1` is the previous residue) |
| `N:CA:C:N+1` | psi dihedral (`+1` is the next residue) |

Common measures also have shorthands, in any case. The column and plot axis then take the shorthand name.

| Shorthand | Measure |
|---|---|
| `phi` | `C-1:N:CA:C` |
| `psi` | `N:CA:C:N+1` |
| `omega` | `CA:C:N+1:CA+1` |
| `tau` | `N:CA:C` |

On Correlations, click a shorthand to add it, or build a measure by clicking atoms.

The full grammar, with searches and criteria, is in [Measures, searches and criteria](criteria.md).

## Reading the results

!!! note "To write"
    How to read each plot, what an outlier looks like, and links to sample output.
