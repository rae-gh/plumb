# 2026-12-12	ralcraft	Superpose onto a reference: x, y, z superposed, ca_dist and atom_dist columns
# 2026-12-12	ralcraft	Plot told the reference so it is drawn apart from the distances
# 2026-12-12	ralcraft	Reference chosen with a radio, not a dropdown
# 2026-12-12	ralcraft	Chains paired by matching residues; pairing shown
# 2026-12-12	ralcraft	Caption: matched reference atoms are faint
# 2026-12-12	ralcraft	Switch to show chains with no match in the reference, off by default
# 2026-12-12	ralcraft	Show hydrogens switch, off; when superposed only matched hydrogens
# 2026-12-12	ralcraft	Show non-amino-acid residues (waters, ligands, ions) switch, off
# 2026-12-12	ralcraft	The three switches side by side in three columns
# 2026-12-12	ralcraft	Calculates straight away when opened from an ensemble example
# 2026-12-13	ralcraft	Superposition redone when the locations change
import pandas as pd
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
import shared.dataframe_maker as dm
import shared.geo_plotter as gp
from plumb.structure.align import superpose, reference_distances

NO_REF = "No superposition"
HYDROGENS = ["H", "D"]

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Atom Map")
cfg.init()

# STREAMLIT LAYOUT ###################################
quote_box = st.container()
intro_box = st.container()
calc_box = st.container()
plot_box = st.container()
footer = st.container()
######################################################

# QUOTE ##############################################
quote_box.caption('''
"Here we shall use the term 'protein structure' in an entirely different sense... Whereas Anfinsen and Redfield have concerned themselves
with the amino acid sequence and topological interconnections of the polypeptide chains, we shall consider mainly the geometrical
aspects - the arrangement of the atoms in space." (Crick & Kendrew, 1957)
''')

# INTRO ##############################################
structures = state.structures()
with intro_box:
    st.write("Every atom of a structure at its position in space, coloured by any of its properties.")
    st.caption(
        "For AlphaFold models the B-factor column holds pLDDT: a confident core, often where experimental structures exist, "
        f"with less certain regions at the edges. Calculated for the {len(structures)} structures in the sidebar. Change them on Structure Choice."
    )

# results belong to one set of structures
key = " ".join(structures)
if ss.get("atom_key") != key:
    ss.atom_df = None
    ss.atom_key = key

# CALCULATION AND PLOT ###############################
with calc_box:
    df = dm.maker_atoms(structures, headings=False, result_key="atom_df", label="Calculate", show=False, auto=ss.pop("atom_auto", False))
    if df is not None and len(df.index) > 0:
        codes = list(dict.fromkeys(df["pdb_code"]))
        if ss.get("atom_ref") not in codes + [NO_REF]:
            ss.atom_ref = codes[0]
        ref = st.radio("Superpose onto", codes + [NO_REF], key="atom_ref", horizontal=True,
                           help="Every structure is superposed onto this one, on the CA atoms of the residues that match it: same residue number, insertion code and amino acid, in chains paired by those matches")
        if ref != NO_REF:
            align_key = (key, ref, dm.view_key())
            if ss.get("atom_align_key") != align_key:
                with st.spinner("Superposing..."):
                    aligned, summary = superpose(df.rename(columns={"atom": "atom_name"}), ref)
                    ss.atom_align = (reference_distances(aligned, ref).rename(columns={"atom_name": "atom"}), summary)
                    ss.atom_align_key = align_key
            df, summary = ss.atom_align
            st.dataframe(summary, hide_index=True, column_config={"chains": "chains paired (own→reference)", "n_ca": "matching CA", "rmsd": st.column_config.NumberColumn("CA RMSD (Å)", format="%.3f")})
            unaligned = summary[summary.rmsd.isna()].pdb_code.tolist()
            if len(unaligned) > 0:
                st.caption(f"Not superposed, fewer than 3 matching CA atoms, so left out: {', '.join(unaligned)}.")
            st.caption("A chain is paired with the reference chain it shares most residues with (same number and amino acid), if they share over half the residues of the shorter chain; chains that pair with nothing are not used. x, y, z are in the reference's frame. ca_dist is the distance from the atom's residue CA to the matching CA in the reference, atom_dist from the atom to the same atom in the reference. "
                       "Coloured by either, the reference is drawn in light grey, faint where another structure has a matching atom, and atoms with no match in the reference in dark grey.")
        tog = st.columns(3)
        if ref != NO_REF:
            unpaired = (df.pdb_code != ref) & df.ref_chain.isna()
            if unpaired.any():
                with tog[0]:
                    show_unpaired = st.toggle("Show chains with no match in the reference", value=False, key="atom_show_unpaired")
                    if not show_unpaired:
                        hidden = sorted({f"{p} {c}" for p, c in zip(df[unpaired].pdb_code, df[unpaired].chain)})
                        st.caption(f"Hidden, no match in the reference: {', '.join(hidden)}.")
                        df = df[~unpaired]
        not_aa = ~df["aa"].isin(gp.AAS)
        if not_aa.any():
            others = df[not_aa]["aa"].value_counts()
            if not tog[1].toggle("Show waters, ligands and ions", value=False, key="atom_show_other",
                                 help="Residues that are not one of the 20 standard amino acids, here: " + ", ".join(f"{a} ({n} atoms)" for a, n in others.head(10).items())):
                df = df[~not_aa]
        is_h = df["element"].astype(str).str.upper().isin(HYDROGENS)
        if is_h.any():
            if not tog[2].toggle("Show hydrogens", value=False, key="atom_show_h"):
                df = df[~is_h]
            elif ref != NO_REF and df.pdb_code.nunique() > 1:
                key_cols = ["ref_chain", "rid", "icode", "aa", "atom"]
                other_h = df[is_h & (df.pdb_code != ref) & df.atom_dist.notna()]
                matched = set(map(tuple, other_h[key_cols].astype(str).to_numpy()))
                ref_h_matched = pd.Series([tuple(k) in matched for k in df[key_cols].astype(str).to_numpy()], index=df.index)
                keep = ~is_h | ((df.pdb_code != ref) & df.atom_dist.notna()) | ((df.pdb_code == ref) & ref_h_matched)
                tog[2].caption(f"Hydrogens are shown only where the same hydrogen is in both the structure and the reference: {int((is_h & keep).sum())} of {int(is_h.sum())}.")
                df = df[keep]
        with st.expander("Expand (x,y,z) dataframe"):
            st.dataframe(df)
with plot_box:
    gp.space_plot(df, headings=False, button=False, ref=ss.get("atom_ref") if ss.get("atom_ref") != NO_REF else None)

# FOOTER #############################################
footer.divider()
footer.caption("Full references are on the [Citations](/Cite) page.")
