# 2026-12-12	ralcraft	Slice tab: click three atoms, 2D slice of 2Fo-Fc
# 2026-12-12	ralcraft	Slice residues are Linear, Central, Planar; click atoms in any order
# 2026-12-12	ralcraft	Slice width and samples sliders, interpolation dropdown
# 2026-12-12	ralcraft	Slice defaults to contour; editable x, y, z per role
# 2026-12-12	ralcraft	Own page; density loaded on demand, X-ray or cryo-EM
# 2026-12-12	ralcraft	Fix click reading the coordinate box instead of the drawing
# 2026-12-12	ralcraft	Coordinate boxes directly under the residue dropdowns
# 2026-12-12	ralcraft	Coordinates as three number boxes, x, y and z
# 2026-12-12	ralcraft	Boxes are the slice points; refilled by click or residue change
# 2026-12-12	ralcraft	Edited boxes get an amber border and distance from the atom
# 2026-12-12	ralcraft	Atom picker in an expander; residues default to CA
# 2026-12-12	ralcraft	Flight controls panel as a fourth column, not wired yet
# 2026-12-12	ralcraft	Flight controls move all three points with navigate
# 2026-12-12	ralcraft	Renamed Navigation; 2 x 2 layout, central and linear above
# 2026-12-12	ralcraft	Back to three residue columns; Navigation expander below the picker
# 2026-12-12	ralcraft	Slice takes 60% of the width, Navigation beside it
# 2026-12-12	ralcraft	Slice pinned to the top, spare height below
# 2026-12-12	ralcraft	Atoms projected onto the slice: cyan in front, lime behind
# 2026-12-12	ralcraft	Home button; in-plane moves round it, out-of-plane to the side
# 2026-12-12	ralcraft	Repeated residues drawn once, default C, CA, O
# 2026-12-12	ralcraft	Colour cap slider to pick out weaker density
# 2026-12-12	ralcraft	Colour cap in σ of the whole map
# 2026-12-12	ralcraft	Show dropdown: density, gradient, Laplacian, critical points
# 2026-12-12	ralcraft	Wlodawer (2017) quote at the top, as on PLUMB pages
# 2026-12-12	ralcraft	Footer: divider, quote source and Citations link, as on PLUMB pages
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from streamlit import session_state as ss
from shared import header as hd
from shared import maps
from plumb.density import mapplothelp as mph
from plumb.geometry import picker as pk
from plumb.space import vectorthree as v3
from plumb.space import spacetransform as sp

DEEP = "#1f3a5f"
EDITED = "#d98e04"
SLICE_HEIGHT = 700
NAV_WIDTH = 400
ROLE_OF = {-1: "linear", 0: "central", 1: "planar"}
HOME = ("HOME", "⌂", "Home: back to the atoms")
IN_PLANE_NAV = [
    [("AC", "↺", "Turn: the picture turns anticlockwise"), ("UP", "↑", "Up: the picture moves up"), ("CL", "↻", "Turn: the picture turns clockwise")],
    [("LE", "←", "Left: the picture moves left"), HOME, ("RI", "→", "Right: the picture moves right")],
    [None, ("DN", "↓", "Down: the picture moves down"), None],
]
OUT_OF_PLANE_NAV = [
    [("FW", "⊕", "Forward: the picture moves away from you"), ("BA", "⊖", "Back: the picture comes toward you")],
    [("TO", "⤒", "Tilt over: the top edge goes away from you"), ("TU", "⤓", "Tilt under: the top edge comes toward you")],
    [("TL", "⤺", "Tilt left: the right edge goes away from you"), ("TR", "⤻", "Tilt right: the right edge comes toward you")],
]
IN_PLANE = 0.01
SHARED_ATOM = {"linear": "C", "central": "CA", "planar": "O"}
SHOW = {"Density": 0, "Gradient": 1, "Laplacian": 2, "Critical points": 3}
SUPPORTS = {"nearest": ["Density"], "linear": ["Density", "Gradient"], "bspline": list(SHOW), "cubic": list(SHOW)}
RB = [(0, "rgb(128,0,0)"), (0.5, "rgb(248,248,255)"), (1, "rgb(25,25,112)")]
CP = [(0, "rgb(128,0,0)"), (0.45, "rgb(255,182,193)"), (0.48, "rgb(0,0,0)"), (0.52, "rgb(0,0,0)"), (0.55, "rgb(176,196,222)"), (1, "rgb(25,25,112)")]


def drawable(pobj):
    out = []
    for chain, rs in pobj.chains.items():
        for r in sorted(rs.values(), key=lambda r: r.ridx):
            if r.amino_acid in pk.AAS:
                out.append((f"{chain} {r.amino_acid} {r.label}", r))
    return out


def consecutive(rs):
    if any(r.seq is None for r in rs):
        return False
    same = rs[0].label_chain == rs[1].label_chain == rs[2].label_chain
    return same and rs[1].seq == rs[0].seq + 1 and rs[2].seq == rs[1].seq + 1


def clear_picked(role=None):
    for o, r in ROLE_OF.items():
        if role is None or r == role:
            ss.slice_roles[r] = None
            ss.slice_xyz[r] = None
    ss.slice_version += 1


def reset_atoms():
    ss.slice_redefault = set(ROLE_OF.values())
    ss.slice_version += 1


def default_atoms(idx):
    affected = {r for r in ROLE_OF.values() if any(idx[r] == idx[d] for d in ss.slice_redefault)}
    for r in affected:
        shared = sum(idx[r] == idx[q] for q in ROLE_OF.values()) > 1
        ss.slice_roles[r] = SHARED_ATOM[r] if shared else "CA"
        ss.slice_refresh.add(r)
    ss.slice_redefault = set()


def fly(nav):
    roles = ["central", "linear", "planar"]
    pts = [v3.VectorThree(*ss.slice_xyz[r]) for r in roles]
    spc = sp.SpaceTransform(pts[0], pts[1], pts[2])
    for r, pt in zip(roles, pts):
        moved = spc.navigate(pt, nav, ss.nav_step, angle=ss.nav_turn * spc.M_PI / 180)
        ss.slice_xyz[r] = (moved.A, moved.B, moved.C)
    ss.slice_version += 1


def go_home():
    ss.slice_refresh = {r for r in ROLE_OF.values() if ss.slice_roles[r] is not None}
    ss.slice_version += 1


def flight_panel(ready):
    with st.container(key="flight"):
        for left, right in zip(IN_PLANE_NAV, OUT_OF_PLANE_NAV):
            cols = st.columns([1, 1, 1, 0.4, 1, 1], gap="xxsmall")
            for c, item in zip(cols[:3] + cols[4:], left + right):
                if item is None:
                    continue
                nav, symbol, tip = item
                if nav == "HOME":
                    c.button(symbol, key="nav_HOME", help=tip, disabled=not ready, on_click=go_home, type="primary", width="stretch")
                else:
                    c.button(symbol, key=f"nav_{nav}", help=tip, disabled=not ready, on_click=fly, args=(nav,), width="stretch")
    cols = st.columns(2)
    cols[0].number_input("Step (Å)", min_value=0.05, max_value=10.0, value=0.5, step=0.1, key="nav_step")
    cols[1].number_input("Turn (°)", min_value=0.5, max_value=90.0, value=4.0, step=1.0, key="nav_turn")


def atom_dots(rs, pts, samples, width):
    spc = sp.SpaceTransform(pts[0], pts[1], pts[2])
    dots = {"in the plane": ([], [], [], "yellow"), "in front": ([], [], [], "cyan"), "behind": ([], [], [], "lime")}
    for o, role in ROLE_OF.items():
        a = rs[o].atoms.get(ss.slice_roles[role]) if ss.slice_roles[role] else None
        if a is None:
            continue
        f = spc.reverse_transformation(v3.VectorThree(a.x, a.y, a.z))
        pos = f.get_point_pos(samples, width)
        if not (0 <= pos.A <= samples - 1 and 0 <= pos.B <= samples - 1):
            continue
        depth = -f.C
        side = "in the plane" if abs(depth) < IN_PLANE else "in front" if depth > 0 else "behind"
        x, y, text, colour = dots[side]
        x.append(pos.B)
        y.append(pos.A)
        text.append(f"{rs[o].amino_acid} {rs[o].label} {a.atom_name}, {role}, {abs(depth):.2f} Å {side}" if side != "in the plane" else f"{rs[o].amino_acid} {rs[o].label} {a.atom_name}, {role}, in the plane")
    traces = []
    for side, (x, y, text, colour) in dots.items():
        if len(x) > 0:
            traces.append(go.Scatter(x=x, y=y, mode="markers", text=text, hovertemplate="%{text}<extra></extra>", marker=dict(color=colour, size=8, line=dict(color="black", width=1)), showlegend=False))
    return traces


def slice_figure(vals, show, plot_type, samples, width, facts, cap):
    plot = mph.MapPlotHelp("FIG")
    if show == "Density":
        return plot.make_plot_slice_2d(vals, plot_type=plot_type, points=[], samples=samples, width=width, title="", hue="GBR", max_value=facts["mean"] + cap * facts["rms"], plotwidth=500)
    if show == "Gradient":
        return plot.make_plot_slice_2d(vals, plot_type=plot_type, points=[], samples=samples, width=width, title="", hue="GBR", max_percent=cap, plotwidth=500)
    fig = plot.make_plot_slice_2d(vals, plot_type=plot_type, points=[], samples=samples, width=width, title="", hue="GBR", plotwidth=500)
    if show == "Laplacian":
        top = max(float(np.percentile(np.abs(vals), cap)), 1e-9)
        fig.data[0].update(colorscale=RB, zmin=-top, zmax=top)
        if plot_type == "contour":
            fig.data[0].update(contours=dict(start=-top, end=top, size=2 * top / 20))
    else:
        fig.data[0].update(colorscale=CP, zmin=-3, zmax=3)
        if plot_type == "contour":
            fig.data[0].update(contours=dict(start=-3, end=3, size=1))
    return fig


def residue_changed(role):
    ss.slice_redefault.add(role)
    ss.slice_version += 1


def xyz_typed(role, keys):
    xyz = tuple(ss[k] for k in keys)
    ss.slice_xyz[role] = None if None in xyz else xyz


def slice_clicked(key):
    points = ss[key]["selection"]["points"]
    if len(points) == 0:
        return
    lab = points[-1]["customdata"]
    if isinstance(lab, list):
        lab = lab[0]
    group = ss.slice_slot_roles[pk.offset_of(lab)]
    role = ss.get("slice_click_role") if ss.get("slice_click_role") in group else group[0]
    ss.slice_roles[role] = pk.name_of(lab)
    ss.slice_refresh.add(role)
    if len(group) > 1:
        ss.slice_click_role = group[(group.index(role) + 1) % len(group)]
    ss.slice_version += 1


def match_note(rs, o, role, xyz):
    name = ss.slice_roles[role]
    a = rs[o].atoms.get(name) if name else None
    if xyz is None:
        return False, ""
    if a is None:
        return True, ":orange[typed, no atom]"
    atom = f"{rs[o].amino_acid} {rs[o].label} {name}"
    dist = sum((p - q) ** 2 for p, q in zip(xyz, (a.x, a.y, a.z))) ** 0.5
    if dist < 0.0005:
        return False, atom
    return True, f":orange[edited: {dist:.2f} Å from {atom}]"


def refresh_xyz(rs):
    missing = []
    for o, role in ROLE_OF.items():
        if role not in ss.slice_refresh:
            continue
        name = ss.slice_roles[role]
        a = rs[o].atoms.get(name) if name else None
        ss.slice_xyz[role] = None if a is None else (a.x, a.y, a.z)
        if name and a is None:
            missing.append(f"{name} in {rs[o].amino_acid} {rs[o].label}")
    ss.slice_refresh = set()
    return missing


# PAGE ###############################################
hd.header("Slice")
st.caption('''
"Ultimately, if there is any doubt or controversy, the electron density map should be the final arbiter." (Wlodawer, 2017)
''')
st.markdown(f'<style>[class*="st-key-edited_"] {{ border: 2px solid {EDITED}; border-radius: 0.5rem; padding: 0.4rem; }} .st-key-flight button {{ min-height: 2rem; padding: 0 0.2rem; font-size: 1.1rem; }}</style>', unsafe_allow_html=True)
ss.slice_roles = ss.get("slice_roles", {r: "CA" for r in ROLE_OF.values()})
ss.slice_refresh = ss.get("slice_refresh", set())
ss.slice_redefault = ss.get("slice_redefault", set(ROLE_OF.values()))
ss.slice_xyz = ss.get("slice_xyz", {r: None for r in ROLE_OF.values()})
ss.slice_version = ss.get("slice_version", 0)

cols = st.columns([1, 1, 1, 1, 1, 1])
code = cols[0].selectbox("Structure", ss.structures, on_change=reset_atoms)
width = cols[1].slider("Width (Å)", min_value=1.0, max_value=50.0, value=8.0, step=0.5)
samples = cols[2].slider("Samples", min_value=10, max_value=500, value=50, step=10)
interp = cols[3].selectbox("Interpolation", ["nearest", "linear", "bspline", "cubic"], index=2)
show = cols[4].selectbox("Show", list(SHOW))
plot_type = cols[5].radio("Plot", ["heatmap", "contour"], index=1)
paths = maps.density_status(code)
if paths is not None:
    res_list = drawable(maps.structure(code, paths["cif"]))
    if len(res_list) == 0:
        st.caption("No standard amino acids to draw in this structure.")
    else:
        names = [n for n, r in res_list]
        cell = dict(zip(ROLE_OF.values(), st.columns(3)))
        slots = []
        for i, (o, role) in enumerate(ROLE_OF.items()):
            default = min(i, len(names) - 1)
            k = cell[role].selectbox(f"{role.capitalize()} residue", range(len(names)), index=default, format_func=lambda j: names[j], key=f"slot_{code}_{o}", on_change=residue_changed, args=(role,))
            slots.append(res_list[k][1])
        rs = dict(zip(ROLE_OF, slots))
        idx = {role: ss[f"slot_{code}_{o}"] for o, role in ROLE_OF.items()}
        if len(ss.slice_redefault) > 0:
            default_atoms(idx)
        slot_of = {role: next(o2 for o2, r2 in ROLE_OF.items() if idx[r2] == idx[role]) for role in ROLE_OF.values()}
        ss.slice_slot_roles = {o: [r for r in ROLE_OF.values() if slot_of[r] == o] for o in ROLE_OF}
        drawn_slots = [o for o in ROLE_OF if len(ss.slice_slot_roles[o]) > 0]
        joined = consecutive(slots)
        titles = [f"{', '.join(r.capitalize() for r in ss.slice_slot_roles[o])} ({names[idx[ROLE_OF[o]]]})" for o in ROLE_OF]
        aas = {o: r.amino_acid for o, r in rs.items()}
        drawn = {pk.label(n, o) for n, o, x, y in pk.residues(aas)[0]}
        for o, role in ROLE_OF.items():
            if ss.slice_roles[role] is not None and pk.label(ss.slice_roles[role], o) not in drawn:
                ss.slice_roles[role] = None
        missing = refresh_xyz(rs)
        points = {}
        for i, (o, role) in enumerate(ROLE_OF.items()):
            xyz = ss.slice_xyz[role]
            if xyz is not None:
                points[role] = xyz
            keys = [f"{axis}_{role}_{ss.slice_version}" for axis in "xyz"]
            edited, note = match_note(rs, o, role, xyz)
            with cell[role].container(key=f"{'edited' if edited else 'matched'}_{role}"):
                for j, c in enumerate(st.columns(3)):
                    c.number_input(f"{role} {'xyz'[j]}", value=None if xyz is None else float(xyz[j]), key=keys[j], step=0.1, format="%.3f", on_change=xyz_typed, args=(role, keys), label_visibility="collapsed", placeholder="xyz"[j])
                if note:
                    st.caption(note)
        picked = [pk.label(ss.slice_roles[role], slot_of[role]) for role in ROLE_OF.values() if ss.slice_roles[role] is not None]
        sharing = [g for g in ss.slice_slot_roles.values() if len(g) > 1]
        key = f"slice_pick_{ss.slice_version}"
        with st.expander("Atom picker"):
            cols = st.columns([5, 1])
            with cols[0]:
                st.caption("Click an atom in each residue, in any order, or type x, y, z under the residue. Click another atom to change it.")
            with cols[1]:
                st.button("Clear", on_click=clear_picked, disabled=len(points) == 0, width="stretch")
            if len(sharing) > 0:
                if ss.get("slice_click_role") not in sharing[0]:
                    ss.slice_click_role = sharing[0][0]
                st.radio("Next click in the shared residue sets", sharing[0], key="slice_click_role", format_func=str.capitalize, horizontal=True)
            fig = pk.figure(aas, picked, joined=joined, titles=titles, main=DEEP, numbered=False, drawn=drawn_slots)
            st.plotly_chart(fig, key=key, on_select=lambda k=key: slice_clicked(k), selection_mode="points", config={"displayModeBar": False}, width="stretch")

        if len(missing) > 0:
            st.warning(f"Not in the structure: {', '.join(missing)}. Pick another atom.")
        slice_col, nav_col = st.columns([3, 2])
        with nav_col:
            st.markdown("**Navigation**")
            with st.container(width=NAV_WIDTH):
                flight_panel(len(points) == 3)
        if len(points) == 3:
            pts = [v3.VectorThree(*points[r]) for r in ["central", "linear", "planar"]]
            with slice_col:
                facts = ss.loaded[code][0]
                if show not in SUPPORTS[interp]:
                    st.warning(f"{interp.capitalize()} interpolation can't give the {show.lower()}: choose bspline or cubic.")
                else:
                    if show == "Density":
                        cap = st.slider("Colour cap (σ)", min_value=0.1, max_value=6.0, value=2.0, step=0.1, help="Density above this many σ (the map's RMS) above the map's mean is drawn at full colour. Lower it to pick out weaker density.")
                        cap_text = f"colour capped at {cap} σ"
                    elif show in ("Gradient", "Laplacian"):
                        cap = st.slider("Colour cap (percentile)", min_value=5, max_value=100, value=95, step=1, help="Values beyond this percentile of the slice are drawn at full colour.")
                        cap_text = f"colour capped at the {cap}th percentile" + (" of the size, centred on zero" if show == "Laplacian" else "")
                    else:
                        cap = None
                        cap_text = "−3 maximum (red) to +3 minimum (blue), 0 where the gradient is not small"
                    with st.spinner("Slicing...", show_time=True):
                        mf = maps.map_functions(code, paths["map"], paths["cif"], interp)
                        vals = mf.get_slice(pts[0], pts[1], pts[2], width, samples, interp, deriv=SHOW[show], ret_type="2d")
                        fig = slice_figure(vals, show, plot_type, samples, width, facts, cap)
                        for trace in atom_dots(rs, pts, samples, width):
                            fig.add_trace(trace)
                        fig.update_layout(width=None, height=SLICE_HEIGHT)
                        fig.update_yaxes(scaleanchor="x", scaleratio=1, constrain="domain", constraintoward="top")
                        fig.update_xaxes(constrain="domain", constraintoward="left")
                    st.caption(f"{code} {paths['map_name']} ({paths['method']}) {show.lower()}, {width} Å across, {samples} × {samples} samples, {interp} interpolation, {cap_text}")
                    st.plotly_chart(fig, width="stretch")

# FOOTER #############################################
st.divider()
st.caption("The quote is from Wlodawer (2017). Full references are on the [Citations](/Cite) page.")
