# Using the web app

Open [plumb-bio.streamlit.app](https://plumb-bio.streamlit.app). No login or installation is needed.

## Pages

| Page | What it does |
|---|---|
| Structure Search | Find PDB entries and AlphaFold models from a gene name and species |
| Correlation | Plot any geometric measure against any other |
| Contact Map | Distances between atoms across a structure |
| 3d Space | Atoms in 3D, coloured by B-factor or pLDDT |
| Validation | Compare geometry with Engh and Huber ideal values |
| Criteria | Find the residues that meet a condition you define |
| Help | The query grammar, with examples |

## Choosing structures

Enter PDB codes (e.g. `1ycs`) or AlphaFold models (e.g. `AF-P04637-F1-model_v6`), separated by spaces, or upload your own PDB or mmCIF file.

## Writing a measure

Two, three or four atoms give a distance, angle or dihedral:

| Measure | Meaning |
|---|---|
| `N:CA` | N to CA bond length |
| `N:CA:C` | tau angle |
| `C-1:N:CA:C` | phi dihedral (`-1` is the previous residue) |
| `N:CA:C:N+1` | psi dihedral (`+1` is the next residue) |

The full grammar is on the app's Help page.

## Reading the results

!!! note "To write"
    How to read each plot, what an outlier looks like, and links to sample output.
