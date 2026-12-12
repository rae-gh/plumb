# 2026-12-12	ralcraft	Removed unused old loader and geometry imports
# 2026-12-12	ralcraft	Ramachandran plots and counts use residues with both phi and psi
# 2026-12-12	ralcraft	Contact map: 1,1 top left, axis labels every 5 residues (MET 1)
# 2026-12-12	ralcraft	Hovers name the residue with insertion code (MET 52A chain A)
# 2026-12-12	ralcraft	Contact map uses the full page width
# 2026-12-12	ralcraft	Caption counts residues with no value per measure
# 2026-12-12	ralcraft	Contact map hides contacts to unchosen chains
# 2026-12-12	ralcraft	Correlations plot uses the full page width
# 2026-12-12	ralcraft	Ramachandran hue can be dssp or altlocs
# 2026-12-12	ralcraft	Differences plot: x, y and hue from the difference table
# 2026-12-12	ralcraft	3D view of superposed CA traces
# 2026-12-12	ralcraft	3D view coloured by CA distance to the reference
# 2026-12-12	ralcraft	CA-trace 3D view removed; Atom Map shows superposition
# 2026-12-12	ralcraft	Atom Map can show all structures together
# 2026-12-12	ralcraft	Reference and atoms with no value drawn in grey, apart from the colour scale
# 2026-12-12	ralcraft	Atom Map plot uses the full page width
# 2026-12-12	ralcraft	Atoms with no match in the reference drawn fainter
# 2026-12-12	ralcraft	Atom Map hue defaults to ca_dist with several structures
# 2026-12-12	ralcraft	Atom Map structures chosen with a multiselect, all by default
# 2026-12-12	ralcraft	Text hues with missing values (e.g. ref_chain) show as 'no value'
# 2026-12-12	ralcraft	Reference atoms with a match drawn faint, not the unmatched atoms
# 2026-12-12	ralcraft	Element hue: standard colours, sizes scaled by atomic weight
# 2026-12-12	ralcraft	Atom Map legend symbols and text larger
# 2026-12-12	ralcraft	Hydrogens more opaque on the Atom Map
# 2026-12-12	ralcraft	Hydrogens: faint grey outline, almost clear fill
# 2026-12-12	ralcraft	Hydrogens: small white dots, no outline, so they do not hide the structure
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objs as go
from shared import config as cfg
from plumb.structure import elements
import numpy as np
import math

AAS = ["ALA", "ARG", "ASN", "ASP", "CYS", "GLN", "GLU", "GLY", "HIS", "ILE",
       "LEU", "LYS", "MET", "PHE", "PRO", "SER", "THR", "TRP", "TYR", "VAL"]
AA_COLOURS = dict(zip(AAS, px.colors.qualitative.Dark24))


def col_label(col):
    if col == "bfactor":
        return f"{col} (B-factor, pLDDT for AlphaFold)"
    if col.startswith("bf_"):
        return f"{col} (average B-factor, pLDDT for AlphaFold)"
    if col.startswith("occ_"):
        return f"{col} (average occupancy)"
    return col


CORR_HEIGHT = 700
MATCHED_REF_OPACITY = 0.12
H_SIZE = 1.2


def plot_cols(df):
    # info_ columns are text describing the atoms matched, not something to plot
    return [c for c in df.columns if not c.startswith("info_")]


def aa_colours(df, hue):
    # the same colour for each amino acid in every plot, in alphabetical order;
    # other text hues, e.g. pdb_code, get well separated colours, fixed by sorted value
    if hue != "aa":
        if hue not in df.columns or pd.api.types.is_numeric_dtype(df[hue]):
            return {}
        order = sorted({str(v) for v in df[hue]})
        pal = px.colors.qualitative.Dark24
        return dict(color_discrete_map={v: pal[i % len(pal)] for i, v in enumerate(order)}, category_orders={hue: order})
    order = AAS + sorted(set(df["aa"]) - set(AAS))
    return dict(color_discrete_map=AA_COLOURS, category_orders={"aa": order})



def residue_label(df):
    lab = df["aa"].astype(str) + " " + df["rid"].astype(int).astype(str)
    if "icode" in df.columns:
        lab = lab + df["icode"].fillna("").astype(str)
    if "chain" in df.columns:
        lab = lab + " chain " + df["chain"].astype(str)
    return lab


def missing_caption(df):
    lines = []
    for m in [c[5:] for c in df.columns if c.startswith("info_")]:
        gone = df[df[m].isna()]
        if len(gone.index) > 0:
            top = gone["aa"].value_counts().head(3)
            n = len(gone.index)
            lines.append(f"{m}: {n} residue{'s' if n > 1 else ''} with no value ({', '.join(f'{c} {a}' for a, c in top.items())})")
    if len(lines) > 0:
        st.caption("  \n".join(lines))


def geo_plot(df_geos, headings=True, button=True):
    cfg.init()
    if df_geos is not None:        
        if len(df_geos.index) > 0:
            if headings:
                st.write("### (3/3) Visualisation")
            ax_cols = plot_cols(df_geos)
            ax_colsZ = plot_cols(df_geos)
            ax_colsZ.insert(0,"Probability density plot")
            meas = [c for c in ax_cols if "info_" + c in df_geos.columns]
            x_def = meas[0]
            y_def = meas[1] if len(meas) > 1 else "rid"
            z_def = meas[2] if len(meas) > 2 else "Probability density plot"
            cols = st.columns([1,2,2,2,1])
            with cols[1]:
                x_ax1 = st.selectbox("x-axis", ax_cols,index=ax_cols.index(x_def), format_func=col_label)
            with cols[2]:
                y_ax1 = st.selectbox("y-axis",ax_cols,index=ax_cols.index(y_def), format_func=col_label)
            with cols[3]:
                z_ax1 = st.selectbox("z-axis (hue)",ax_colsZ,index=ax_colsZ.index(z_def), format_func=col_label)
                    
            if not button or st.button("Calculate geo plot"):                    
                if z_ax1 == "Probability density plot":
                    fig = px.density_contour(df_geos, x=x_ax1, y=y_ax1, title="", height=CORR_HEIGHT)
                    fig.update_traces(contours_coloring="fill", contours_showlabels = True)
                else:
                    fig = px.scatter(df_geos.assign(residue=residue_label(df_geos)), x=x_ax1, y=y_ax1, color=z_ax1, **aa_colours(df_geos, z_ax1), title="", height=CORR_HEIGHT, opacity=0.7,color_continuous_scale=px.colors.sequential.Viridis,
                                     hover_name="residue", hover_data={"pdb_code": True})
                st.plotly_chart(fig, width="stretch")
                missing_caption(df_geos)
                
def diff_plot(df_diff):
    if df_diff is None or len(df_diff.index) == 0:
        return
    df = df_diff.assign(pair=df_diff["pdb_code_1"] + " vs " + df_diff["pdb_code_2"])
    ax_cols = [c for c in df.columns if c not in ["pdb_code_1", "pdb_code_2"]]
    ax_colsZ = ["Probability density plot"] + ax_cols
    diffs = [c for c in ax_cols if c.startswith("d_")]
    x_def = diffs[0] if len(diffs) > 0 else "rid"
    y_def = diffs[1] if len(diffs) > 1 else "rid"
    cols = st.columns([1,2,2,2,1])
    x_ax = cols[1].selectbox("x-axis", ax_cols, index=ax_cols.index(x_def), key="diff_x")
    y_ax = cols[2].selectbox("y-axis", ax_cols, index=ax_cols.index(y_def), key="diff_y")
    z_ax = cols[3].selectbox("z-axis (hue)", ax_colsZ, index=ax_colsZ.index("pair"), key="diff_z")
    if z_ax == "Probability density plot":
        fig = px.density_contour(df, x=x_ax, y=y_ax, title="", height=CORR_HEIGHT)
        fig.update_traces(contours_coloring="fill", contours_showlabels=True)
    else:
        fig = px.scatter(df.assign(residue=residue_label(df)), x=x_ax, y=y_ax, color=z_ax, **aa_colours(df, z_ax), title="", height=CORR_HEIGHT, opacity=0.7,
                         color_continuous_scale=px.colors.sequential.Viridis, hover_name="residue", hover_data={"pair": True})
    st.plotly_chart(fig, width="stretch")


def rama_fig(df, title, hue, img, df_all):
    fig = px.scatter(df.assign(residue=residue_label(df)), x="C-1:N:CA:C", y="N:CA:C:N+1", color=hue, **aa_colours(df_all, hue), title="", opacity=0.6, color_continuous_scale="temps",
                     hover_name="residue", hover_data={"pdb_code": True})
    fig.update_layout(title=title, autosize=False,
        xaxis=dict(zeroline=False, domain=[0, 0.85], showgrid=False, range=[-180, 180]),
        yaxis=dict(zeroline=False, domain=[0, 0.85], showgrid=False, range=[-180, 180]),
        height=500, width=500, bargap=0, hovermode="closest", showlegend=True)
    fig.add_layout_image(dict(source=img, xref="x", yref="y", x=0, y=180, xanchor="center", sizex=360, sizey=360, sizing="stretch", opacity=0.35, layer="below"))
    return fig


def rama_panels(df):
    return [
        ("Excluding PRO and GLY", "rama_all.png", df[(df.aa != "PRO") & (df.aa != "GLY")]),
        ("PRO", "rama_pro.png", df[df.aa == "PRO"]),
        ("GLY", "rama_gly.png", df[df.aa == "GLY"]),
    ]


def geo_plot_ramachandran(df_geos, headings=True, button=True):
    from PIL import Image
    imgs = {f: Image.open(cfg.STATIC + f) for f in ["rama_all.png", "rama_pro.png", "rama_gly.png"]}
    if df_geos is None or len(df_geos.index) == 0:
        return
    df_missing = df_geos
    df_geos = df_geos.dropna(subset=["C-1:N:CA:C", "N:CA:C:N+1"])
    if headings:
        st.write("### Overlay Ramachandran")
    ax_colsZ = [c for c in ["aa","dssp","altlocs","pdb_code","resolution","chain","rid","bf_C-1:N:CA:C","bf_N:CA:C:N+1"] if c in df_geos.columns]
    pdbs = sorted(set(df_geos["pdb_code"]))
    sets = [("All structures", df_geos)] if len(pdbs) > 1 else []
    sets += [(pdb, df_geos[df_geos.pdb_code == pdb]) for pdb in pdbs]
    cols = st.columns([1,2,2,3])
    with cols[0]:
        st.write("hue:")
    with cols[1]:
        hue = st.selectbox("z-axis (hue)", ax_colsZ, index=0, label_visibility="collapsed", format_func=col_label)
    with cols[2]:
        horizontal = st.checkbox("Horizontal layout", value=True)
    if not horizontal and len(sets) > 1:
        with cols[3]:
            name = st.selectbox("Structures", [n for n, d in sets], label_visibility="collapsed")
        sets = [(n, d) for n, d in sets if n == name]
    if not button or st.button("Calculate geo plot"):
        if horizontal:
            cols = st.columns([1,7,7,7,1])
            for i, (panel, f, d) in enumerate(rama_panels(df_geos)):
                cols[i + 1].write(f"**{panel}**")
            for name, df in sets:
                for i, (panel, f, d) in enumerate(rama_panels(df)):
                    with cols[i + 1]:
                        st.plotly_chart(rama_fig(d, f"{name} ({len(d.index)})", hue, imgs[f], df_geos), width="content")
        else:
            cols = st.columns([1,9,1])
            name, df = sets[0]
            with cols[1]:
                for panel, f, d in rama_panels(df):
                    st.plotly_chart(rama_fig(d, f"{panel}, {name} ({len(d.index)})", hue, imgs[f], df_geos), width="content")
        missing_caption(df_missing)


def space_plot(df_atoms, headings=True, button=True, ref=None):
    cfg.init()
    if df_atoms is not None and len(df_atoms.index) > 0:
        if headings:
            st.write("### (3/3) Visualisation")
        ax_cols = list(["x","y","z"])
        ax_colsZ = list(df_atoms.columns)

        #dim = st.radio("dimensions",["1d","2d","3d"],index=1)
        dim = "3d"

        cols = st.columns([2,2,1])
        with cols[0]:
            pdbs = list(df_atoms["pdb_code"].unique())
            chosen = st.multiselect("pdb", pdbs, default=pdbs)
                                                                        
        if dim == "1d":
            st.write("Comparitive structures through 1d plots of distance, chain A")
            cols = st.columns([5,1,5])            
            min_rid = min(df_atoms.loc[df_atoms['atom'] == "CA"]["rid"])
            max_rid = max(df_atoms.loc[df_atoms['atom'] == "CA"]["rid"])            
            with cols[0]:
                start_rid,end_rid = st.slider('Select start/end residues', min_rid, max_rid, (min_rid, max_rid))
            with cols[2]:
                rid_val = st.slider("Residue from which distance calculated",min_value = start_rid,max_value=end_rid,step=1)                                    
            df_ca = df_atoms.loc[df_atoms['atom'] == "CA"]
            df_ca = df_ca.loc[df_ca['chain'] == "A"]
            matching_pdbs = set(df_ca.loc[df_ca["rid"] == rid_val]["pdb_code"].to_list())
            st.write(matching_pdbs)
        else:            
            #with cols[1]:
            #    x_ax1 = st.selectbox("x-axis", ax_cols,index=0)
            #with cols[2]:
            #    y_ax1 = st.selectbox("y-axis",ax_cols,index=1)
            #if dim == "3d":
            #    with cols[3]:
            #        z_ax1 = st.selectbox("z-axis",ax_cols,index=2)
            #    with cols[4]:
            #        h_ax1 = st.selectbox("hue",ax_colsZ,index=0)        
            #else:
            x_ax1,y_ax1,z_ax1 = "x","y","z"
            with cols[1]:
                h_def = "ca_dist" if "ca_dist" in ax_colsZ and df_atoms["pdb_code"].nunique() > 1 else "bfactor"
                h_ax1 = st.selectbox("hue",ax_colsZ,index=ax_colsZ.index(h_def) if h_def in ax_colsZ else 0, format_func=col_label)
                
        df_use = df_atoms[df_atoms['pdb_code'].isin(chosen)]
        if len(df_use.index) == 0:
            st.caption("Choose at least one structure.")
            return
        df_use = df_use.assign(residue=df_use["pdb_code"].astype(str) + " " + residue_label(df_use) + " " + df_use["atom"].astype(str))
        if not button or st.button("Calculate geo plot"):                    
            if dim == "1d":
                df_ca = df_use.loc[df_use['atom'] == "CA"]
                df_ca = df_ca.loc[df_ca['chain'] == "A"]
                df_ca = df_ca.loc[df_ca['rid'] >= start_rid]
                df_ca = df_ca.loc[df_ca['rid'] <= end_rid]
                df_ca = df_ca[df_ca["pdb_code"].isin(matching_pdbs)]
                df_ca["magnitude"] = -1
                for idx, row in df_ca.iterrows():
                    this_pdb = row["pdb_code"]                        
                    if rid_val in list(df_ca.loc[df_ca['pdb_code'] == this_pdb]["rid"]):
                        try:
                            df_one = df_ca.loc[df_ca['pdb_code'] == this_pdb]
                            df_two = df_one.loc[df_one['rid'] == rid_val]
                            if len(df_two["x"]) > 1:
                                print(df_two)             
                            root_x = float(df_two["x"])
                            root_y = float(df_two["y"])
                            root_z = float(df_two["z"])
                            this_x = float(row["x"])
                            this_y = float(row["y"])
                            this_z = float(row["z"])
                            magnitude = float(math.sqrt((root_x - this_x)*(root_x - this_x)+(root_y - this_y)*(root_y - this_y)+(root_z - this_z)*(root_z - this_z)))
                            pd.options.mode.chained_assignment = None                                
                            df_ca.loc[idx, 'magnitude'] = float(magnitude)
                        except Exception  as e:
                            print(e)
                df_ca = df_ca.loc[df_ca["magnitude"] >= 0]
                fig = px.scatter(df_ca, x="rid", y="pdb_code", color="magnitude",title=f"Magnitude from rid {rid_val}",width=500, height=500, opacity=0.7,color_continuous_scale=px.colors.sequential.Viridis)                        
                fig.add_vline(x=rid_val, line_width=0.5, line_dash="dash", line_color="red")
                fig.update_xaxes(tickangle=45)
                fig.update_yaxes(tickangle=-15)
                st.plotly_chart(fig, width="content")
            elif dim == "2d":
                fig = px.scatter(df_use, x=x_ax1, y=y_ax1, color=h_ax1, **aa_colours(df_use, h_ax1), title="",width=500, height=500, 
                                 opacity=0.7,color_continuous_scale=px.colors.sequential.Viridis, hover_name="residue")
                st.plotly_chart(fig, width="content")
            else:
                # Check if the hue column is categorical or numeric
                if not pd.api.types.is_numeric_dtype(df_use[h_ax1]):
                    df_use = df_use.assign(**{h_ax1: df_use[h_ax1].fillna("no value").astype(str)})
                    # Use discrete colors for categorical data
                    colours = aa_colours(df_use, h_ax1)
                    if h_ax1 == "element":
                        colours = dict(color_discrete_map={e: elements.colour(e) for e in df_use["element"].unique()})
                    fig = px.scatter_3d(df_use, x=x_ax1, y=y_ax1, z=z_ax1, color=h_ax1, **colours, title="",
                        height=CORR_HEIGHT, opacity=0.5, hover_name="residue")
                else:
                    # Use continuous color scale for numeric data; the reference and atoms with no value are drawn apart in grey
                    dist_hue = ref is not None and h_ax1 in ["ca_dist", "atom_dist"]
                    is_ref = df_use["pdb_code"] == ref if dist_hue else pd.Series(False, index=df_use.index)
                    no_value = df_use[h_ax1].isna() & ~is_ref
                    df_val = df_use[~is_ref & ~no_value]
                    key = ["ref_chain", "rid", "icode", "aa"] + (["atom"] if h_ax1 == "atom_dist" else [])
                    matched = set(map(tuple, df_val[key].astype(str).to_numpy())) if dist_hue else set()
                    ref_matched = is_ref & pd.Series([tuple(k) in matched for k in df_use[key].astype(str).to_numpy()], index=df_use.index) if dist_hue else is_ref
                    fig = px.scatter_3d(df_val, x=x_ax1, y=y_ax1, z=z_ax1, color=h_ax1,title="",
                        height=CORR_HEIGHT, opacity=0.5,
                        color_continuous_scale="Sunset_r", hover_name="residue")
                    for name, rows, colour, alpha in [(f"reference ({ref}), matched", df_use[ref_matched], "#c8c8c8", MATCHED_REF_OPACITY),
                                                      (f"reference ({ref}), no match", df_use[is_ref & ~ref_matched], "#c8c8c8", 0.5),
                                                      ("no value", df_use[no_value], "#555555", 0.5)]:
                        if len(rows.index) > 0:
                            fig.add_trace(go.Scatter3d(x=rows[x_ax1], y=rows[y_ax1], z=rows[z_ax1], mode="markers", name=name, opacity=alpha,
                                                       marker=dict(color=colour), text=rows["residue"], hovertemplate="%{text}<extra></extra>"))
                    fig.update_layout(showlegend=True, legend=dict(x=0, y=1))
                fig.update_traces(marker=dict(size=3,line=dict(width=0,color='silver')),selector=dict(mode='markers'))
                if h_ax1 == "element":
                    for t in fig.data:
                        if t.name in set(df_use["element"].astype(str)):
                            t.marker.size = elements.size(t.name)
                            if t.name.upper() == "H":
                                t.marker.size = H_SIZE
                fig.update_layout(scene=dict(aspectmode="data"), margin=dict(l=0, r=0, t=0, b=0), legend=dict(itemsizing="constant", font=dict(size=14)))
                st.plotly_chart(fig, width="stretch")

def info_chain(info, i):
    parts = info.strip("()").split(")(")
    return parts[i].split("|")[0] if i < len(parts) else ""


def info_atom(info, i):
    # info is "(chain|aa|rid|atom|no)(chain|aa|rid|atom|no)": give one atom as "chain A THR 1 CA"
    parts = info.strip("()").split(")(")
    if i >= len(parts):
        return ""
    f = parts[i].split("|")
    if len(f) < 4:
        return parts[i]
    return f"chain {f[0]} {f[1]} {f[2]} {f[3]}"


TICK_EVERY = 5
CONTACT_HEIGHT = 1100


def residue_names(df):
    names = {}
    for rid, aa in zip(df["rid"], df["aa"]):
        names.setdefault(int(rid), aa)
    return names


def contact_plot(df_geo, headings=True, button=True):
    cfg.init()
    if df_geo is None or len(df_geo.index) == 0:
        return
    if headings:
        st.write("### (3/3) Visualisation")
    geo = [c[5:] for c in df_geo.columns if c.startswith("info_")][0]
    # the measure is long, so its columns are renamed to "distance"
    df_geo = df_geo.rename(columns={c: c.replace(geo, "distance") for c in df_geo.columns})
    off = st.session_state.get("chain_off", set())
    if len(off) > 0:
        partner = [f"{p} {info_chain(i, 1)}" for p, i in zip(df_geo["pdb_code"], df_geo["info_distance"])]
        df_geo = df_geo[[c not in off for c in partner]]
        if len(df_geo.index) == 0:
            st.caption("No contacts between the chosen chains.")
            return
    ax_colsZ = plot_cols(df_geo)
    cols = st.columns([1,6,6,1])
    with cols[1]:
        pdb = st.selectbox("Structure", ["all"] + sorted(df_geo["pdb_code"].unique()), index=0)
    with cols[2]:
        if st.session_state.get("ct_hue") not in ax_colsZ:
            st.session_state.ct_hue = "distance"
        hue = st.selectbox("hue", ax_colsZ, key="ct_hue", format_func=col_label)
    df_all = df_geo
    if pdb != "all":
        df_geo = df_geo[df_geo["pdb_code"] == pdb]
    if not button or st.button("Calculate geo plot"):
        df_geo = df_geo.assign(atom1=df_geo["info_distance"].map(lambda i: info_atom(i, 0)),
                                atom2=df_geo["info_distance"].map(lambda i: info_atom(i, 1)))
        custom = ["pdb_code", "atom1", "atom2", "distance"]
        hover = "%{customdata[0]}<br>residue: %{customdata[1]}<br>contact: %{customdata[2]}<br>distance %{customdata[3]:.2f} Å"
        if hue not in custom:
            custom.append(hue)
            hover += "<br>" + hue + " %{customdata[4]}"
        fig = px.scatter(df_geo, x="rid", y="rid2_distance", color=hue, **aa_colours(df_all, hue), title="",
                         opacity=0.7, color_continuous_scale=px.colors.sequential.Agsunset, custom_data=custom)
        fig.update_traces(hovertemplate=hover + "<extra></extra>")
        lo = int(min(min(df_geo["rid"]), min(df_geo["rid2_distance"])))
        hi = int(max(max(df_geo["rid"]), max(df_geo["rid2_distance"])))
        names = residue_names(df_geo.sort_values("pdb_code"))
        ticks = list(range(lo, hi + 1, TICK_EVERY))
        labels = [f"{names[t]} {t}" if t in names else str(t) for t in ticks]
        fig.update_layout(title=dict(text=f"Contact map ({len(df_geo.index)})", y=0.995), height=CONTACT_HEIGHT,
                          hovermode="closest", showlegend=True, margin=dict(t=130),
                          xaxis=dict(zeroline=False, showgrid=False, range=(lo - 0.5, hi + 0.5), title="residue", side="top",
                                     tickvals=ticks, ticktext=labels, tickangle=-90),
                          yaxis=dict(zeroline=False, showgrid=False, range=(hi + 0.5, lo - 0.5), title="contact residue",
                                     tickvals=ticks, ticktext=labels, scaleanchor="x", scaleratio=1))
        st.plotly_chart(fig, width="stretch")

# taken from 18.3. STRUCTURE QUALITY AND TARGET PARAMETERS
# Table 18.3.2.3. Bond lengths (  ̊ A) and angles (°) of peptide backbone fragments

EH_2006_median = {}
EH_2006_median["N:CA"]=(1.459,1.468,1.456)
EH_2006_median["CA:C"]=(1.525,1.524,1.514)
EH_2006_median["C:O"]=(1.229,1.228,1.232)
EH_2006_median["C:N+1"]=(1.336,1.338,1.326)

EH_2006_median["N:CA:C"]= (111.0,112.1,113.1)
EH_2006_median["CA:C:N+1"]= (117.2,117.1,116.2)
EH_2006_median["CA:C:O"]= (120.1,120.2,120.6)
EH_2006_median["O:C:N+1"]= (122.7,121.1,123.2)
EH_2006_median["C-1:N:CA"]= (121.7,122,122.3)




def val_plot(df_geos,geo,headings=True, button=True):
    cfg.init()
    if df_geos is not None:        
        if len(df_geos.index) > 0:
            if headings:
                st.write("### Validation")

            val_lines = 0,0,0
            if geo in EH_2006_median:
                val_lines = EH_2006_median[geo]
                                                                                                    
            if not button or st.button("Calculate geo plot"):                    
                st.write(f"#### Distribution of {geo}")
                cols = st.columns([1,5,5,5,1])
                for col, name in [(1, "Excluding PRO and GLY"), (2, "PRO"), (3, "GLY")]:
                    cols[col].write(f"**{name}**")
                pdbs = set(df_geos["pdb_code"])
                if len(pdbs) > 1:
                    # first summarise
                    plots_obj = []
                    plots_obj.append((1,"exc PRO&GLY",val_lines[0],df_geos[df_geos.aa != "PRO"][df_geos.aa != "GLY"]))
                    plots_obj.append((2,"PRO",val_lines[1],df_geos[df_geos.aa == "PRO"]))
                    plots_obj.append((3,"GLY",val_lines[2],df_geos[df_geos.aa == "GLY"]))
                    for col,aa,val_line,df in plots_obj:                
                            with cols[col]:                
                                fig = px.histogram(df, 
                                                    x=geo,
                                                    title=f"All structures ({len(df.index)})",
                                                    #marginal="box", # or violin, rug
                                                    color="pdb_code", **aa_colours(df_geos, "pdb_code"), opacity=0.85)
                                if val_line != 0:                         
                                    fig.add_vline(x=val_line, line_dash = 'dash', line_color = 'crimson', annotation_text=f"E&H",annotation_textangle=55,annotation_position="top")
                                
                                fig.update_annotations(font=dict(color="black"))
                                fig.update_traces(marker=dict(line=dict(width=0.2,color='white')))                                                         
                                st.plotly_chart(fig, width="stretch")

                
                for pdb in pdbs:            
                    df_geos_pdb = df_geos[df_geos.pdb_code == pdb]                
                    plots_obj = []
                    plots_obj.append((1,"exc PRO&GLY",val_lines[0],df_geos_pdb[df_geos_pdb.aa != "PRO"][df_geos_pdb.aa != "GLY"]))
                    plots_obj.append((2,"PRO",val_lines[1],df_geos_pdb[df_geos_pdb.aa == "PRO"]))
                    plots_obj.append((3,"GLY",val_lines[2],df_geos_pdb[df_geos_pdb.aa == "GLY"]))
                    for col,aa,val_line,df in plots_obj:                
                        with cols[col]:                
                            fig = px.histogram(df, 
                                                x=geo,
                                                title=f"{pdb} ({len(df.index)})",                                            
                                                color_discrete_sequence=['CornflowerBlue'],opacity=1)
                            fig.add_vline(x=np.median(df[geo]), line_dash = 'dash', line_color = 'Gold', annotation_text="median",annotation_textangle=55,annotation_position="top")
                            fig.add_vline(x=np.quantile(df[geo],0.25), line_dash = 'dash', line_color = 'Gold', annotation_text="25%",annotation_textangle=55,annotation_position="top")
                            fig.add_vline(x=np.quantile(df[geo],0.75), line_dash = 'dash', line_color = 'Gold', annotation_text="75%",annotation_textangle=55,annotation_position="top")
                            if val_line != 0:                         
                                fig.add_vline(x=val_line, line_dash = 'dash', line_color = 'crimson', annotation_text=f"E&H",annotation_textangle=55,annotation_position="top")

                            #fig.update_annotations(font=dict(family="sans serif", size=14, color="navy"))
                            fig.update_annotations(font=dict(color="black"))
                            fig.update_traces(marker=dict(line=dict(width=0.2,color='white')))                                 
                            #if len(geo.split(":")) == 2:
                            #    fig.update_traces(xbins=dict(size=0.0025))
                            #else:
                            #    fig.update_traces(xbins=dict(size=0.5))
                            st.plotly_chart(fig, width="stretch")

                                
                    