# 2026-12-12	ralcraft	Iron written (FE), elements from the file
# 2026-12-13	ralcraft	Alternate locations section: 1ejg:B, altlocs hue
# 2026-12-13	ralcraft	Restrictions rewritten for the gemmi loader
# 2026-12-13	ralcraft	Alternate locations: covers and the Locations popup, not 1ejg:B
# 2026-12-13	ralcraft	Highlight popup described
import streamlit as st
from shared import config as cfg
from shared import header as hd


st.set_page_config(
        page_title="PLUMB",
        page_icon=cfg.STATIC + "plumcrop.png",
        layout="wide",
    )
hd.header("Documentation and help")

st.caption("Full documentation, including the Python library, is at [rae-gh.github.io/plumb](https://rae-gh.github.io/plumb/).")

st.write("### Privacy")
st.write("""
PLUMB is free and open to all, with no login, registration or email address.

- **Your uploads:** structures you upload are held in memory for your session only. They are never saved to disk, never cached, and never shared with other users. They are gone when you close the tab or the session ends.
- **Your choices:** your chosen structures and settings are kept for your session only.
- **Public structures:** structures from the PDB and AlphaFold DB are fetched from PDBe and AlphaFold DB, and may be kept on the server so they load faster next time. These are public data.
- **Searches:** a gene search sends the gene name and taxon to UniProt and the accessions to the AlphaFold DB API. A PDB search sends the method and resolution to the RCSB PDB. Nothing else is sent.
- **Tracking:** PLUMB does not use analytics or track you. The hosting service may keep standard server logs.
""")

st.write("### Alternate locations")
st.write("""
Where a residue was modelled in more than one position, its atoms carry alternate location letters (A, B, ...).
PLUMB reads every location, and each atom **covers** the locations it stands for: an atom shared by all positions covers them all (e.g. ABC),
and an atom with a letter covers that letter. A residue's first letter also covers the letters that residue doesn't have,
so in a structure with A, B and C, a residue with only A and B has A atoms covering AC.

- **Measures stay within one location:** atoms are only joined when their covers overlap, and the **covers** column gives what the row's atoms share.
  N:CA:C with a shared N and CA and a B-only C covers B; an A atom is never joined to a B atom.
- **More than one row per residue:** a residue with alternates gives a row for each location its measures differ in, such as one covering A and one covering B.
- **Choosing locations:** the **Locations** popup beside Chains has a tick box for each letter of each structure. A row is kept if any location it covers is ticked,
  so ticking only B shows the B rows and the rows shared by every location. Residues without alternates are always kept.
- **Comparing locations:** use **covers** as a hue, or Differences, which compares each location with each.
- **Seeing where they are:** the **altlocs** column lists the letters each residue has (e.g. A:THR,B:THR). Residues without alternate locations show as **none**, in pale grey, in both columns.
- **Two amino acids at one position** are labelled with letters too; each location then gives its own amino acid.
""")

st.write("### Highlight")
st.write("""
The **Highlight** popup in the Structures list picks residues to draw in colour on every plot; the rest are grey and see-through behind them.
Write residue numbers and amino acids separated by commas, e.g. `22, 30-35, A 12, CYS`. A number with no chain is in every chain,
insertion codes are ignored, and the same residues are highlighted in every structure.
On a contact map a contact is highlighted when either of its residues is. Colour scales and legends follow the highlighted residues.
The switch turns highlighting off without losing the list, and reports and saved structure sets in My Settings keep it.
""")

st.write("### What PLUMB reads from a structure")
st.write("""
- **Format:** mmCIF from the PDB and AlphaFold DB. Uploads can be mmCIF or PDB format.
- **Models:** model 1 only, e.g. the first model of an NMR ensemble.
- **Alternate locations:** all of them, as described above.
- **Occupancy:** atoms are used whatever their occupancy. The **occ_** columns give it, and the **occ** criterion selects on it, e.g. occ|>0.5.
- **Insertion codes:** residues such as 52A are included. **rid** stays the number, 52, and the **icode** column gives the letter.
- **Chains:** +1 and -1 stay within one chain; searches for nearby atoms cross chains.
- **Water and ligands** are included. Use the criterion **aa|20** to keep only the 20 standard amino acids.
- **Elements** are read from the structure file, so iron is (FE) and selenium (SE).
""")

st.write("### Shorthands")
st.write("These names can be used in place of the atoms, in any case. The column and plot axis then take the shorthand name.")
st.table({"Shorthand": ["phi", "psi", "omega", "tau"], "Measure": ["C-1:N:CA:C", "N:CA:C:N+1", "CA:C:N+1:CA+1", "N:CA:C"], "Kind": ["dihedral", "dihedral", "dihedral (peptide bond after the residue)", "angle"]})

st.write("### Measures")
st.write("""
A measure is 2, 3 or 4 atoms separated by colons, giving a distance (Å), an angle or a dihedral (degrees).
Atoms are named as in the PDB, e.g. N, CA, C, O, CB, SG. A plain atom is in the same residue; +1 and -1 move to the next and previous residue.
Every example on this page has been checked against PLUMB.
""")
st.table({
    "Measure": ["N:CA", "N:CA:C", "C-1:N:CA:C", "C:N+1", "N[aa|GLY]:CA", "MINDIS|CA-1:CA:CA+1", "MAXDIS|N:CA:C:O"],
    "Meaning": [
        "the N to CA bond length",
        "the angle at CA (tau)",
        "the dihedral from the previous residue's C (phi)",
        "the peptide bond to the next residue",
        "N to CA in glycines only",
        "the shortest distance between any two of the atoms, instead of the angle",
        "the longest distance between any two of the atoms, instead of the dihedral",
    ],
})

st.write("### Searches")
st.write("""
A search finds the atom to measure to, rather than naming it. The first atom is named as usual; the second is a search:

- **{O,N}** searches for atoms by name: here any O or N.
- **(O,N)** searches by element: any oxygen or nitrogen, including side chains, water and ligands. Iron is written **(FE)**: elements are read from the structure file.
- **&k** after the atoms means at least k residues away: &1 any other residue, &2 also skips the neighbours. Without it the search includes the atom's own residue, and the atom itself if it matches.
- **@n** picks the next nearest: @1 is the 2nd nearest, @2 the 3rd. **@i** takes every match, not only the nearest, and needs a distance range.
- Write **&** before **@**, e.g. {O&1@1}. The other order, {O@1&1}, fails.
""")
st.table({
    "Search": ["N:{O&1}", "N:{O&2}", "N:{O,N&1}", "N:(O&1)", "N:{O&1@1}", "N:{O&2}[dis|2.5><3.5]", "SG:{SG&1}[dis|1.5><2.5]", "CA:{CA&2@i}[dis|0.5><8]", "OG[aa|SER]:{O,N&1}[dis|2.4><3.4]", "(FE):(N,O,S&1@i)[dis|1.5><3,aa|20]"],
    "Meaning": [
        "the nearest O in another residue",
        "the nearest O at least 2 residues away",
        "the nearest O or N in another residue",
        "the nearest oxygen of any kind in another residue, water included",
        "the 2nd nearest O in another residue",
        "backbone hydrogen bonds: the nearest O at least 2 residues away, 2.5 to 3.5 Å",
        "disulfide bonds",
        "every CA within 8 Å, at least 2 residues away: a contact map",
        "serine OG to the nearest O or N in another residue, 2.4 to 3.4 Å",
        "every protein N, O or S within 3 Å of an iron",
    ],
})

st.write("### Criteria")
st.write("""
Square brackets after an atom restrict it; separate several criteria with commas.
After a search they apply to the atom found, and **dis** limits the distance to it, so the nearest atom inside the range is taken.

| Criterion | Meaning | Example |
|---|---|---|
| aa\\|GLY | only this amino acid | N[aa\\|GLY]:CA |
| aa\\|20 | only the 20 standard amino acids, so no water or ligands | N:(O&1)[aa\\|20] |
| ~aa\\|HOH | anything but this, here water | N:(O&1)[~aa\\|HOH] |
| dis\\|2.5><3.5 | distance between 2.5 and 3.5 Å | N:{O&2}[dis\\|2.5><3.5] |
| dis\\|<8 | distance up to 8 Å | CA:{CA&2@i}[dis\\|<8] |
| dis\\|3<>20 | distance outside 3 to 20 Å | |

Correlations (the Criteria option) and Contact Map build these searches for you, and show each one in words. Searches for the nearest partner give one value per residue and belong on Correlations; searches for every partner in range (@i) give one row per pair and belong on Contact Map.
""")
