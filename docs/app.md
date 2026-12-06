# Using the web app

Open [plumb-bio.streamlit.app](https://plumb-bio.streamlit.app). No login or installation is needed.

## Pages

| Page | What it does |
|---|---|
| Structure Choice | Choose the structures to analyse: search by gene, search the PDB, or upload your own |
| Correlation | Plot any geometric measure against any other |
| Contact Map | Distances between atoms across a structure |
| 3d Space | Atoms in 3D, coloured by B-factor or pLDDT |
| Validation | Compare geometry with Engh and Huber ideal values |
| Criteria | Find the residues that meet a condition you define |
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

The full grammar is on the app's Help page.

## Reading the results

!!! note "To write"
    How to read each plot, what an outlier looks like, and links to sample output.
