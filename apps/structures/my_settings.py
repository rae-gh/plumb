# 2026-12-13	ralcraft	My Settings: named structure sets and reports, downloaded and uploaded as JSON
# 2026-12-13	ralcraft	Folder for uploaded files per set; Use reads them from it locally
# 2026-12-13	ralcraft	Structure sets save and restore the Highlight
import json
import streamlit as st
from streamlit import session_state as ss
from shared import config as cfg
from shared import header as hd
from shared import state
from plumb.report import settings as rs
from plumb.report.data import upload_path

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("My Settings")
cfg.init()
if "my_settings" not in ss:
    ss.my_settings = rs.empty()
my = ss.my_settings

# STREAMLIT LAYOUT ###################################
intro_box = st.container()
sets_box = st.container()
reports_box = st.container()
file_box = st.container()
######################################################


def save_structures():
    name = ss.my_new_set.strip()
    my["structures"][name] = {"codes": list(ss.ls_structures), "chains_off": sorted(ss.chain_off), "locations_off": sorted(ss.loc_off)}
    if state.active_highlight() != "":
        my["structures"][name]["highlight"] = state.active_highlight()
    if ss.get("my_new_folder", "").strip() != "":
        my["structures"][name]["folder"] = ss.my_new_folder.strip()
    ss.my_new_set = ""
    ss.my_new_folder = ""


def use_structures(name):
    sset = my["structures"][name]
    # uploaded files not already in this session are read from the set's folder, when PLUMB can see it
    missing = []
    for code in sset["codes"]:
        if code.startswith("upload:") and code not in ss.uploads:
            path = upload_path(code, [sset.get("folder", "")])
            if path == "":
                missing.append(code[len("upload:"):])
                continue
            with open(path) as f:
                ss.uploads[code] = {"text": f.read(), "cif": not path.lower().endswith((".pdb", ".ent"))}
    ss.my_missing = missing
    state.set_structures(list(sset["codes"]))
    ss.editing = False
    ss.chain_off = set(sset.get("chains_off", []))
    ss.loc_off = set(sset.get("locations_off", []))
    ss.highlight = sset.get("highlight", "")
    ss.hl_on = True


def remove_structures(name):
    del my["structures"][name]
    my["reports"] = [r for r in my["reports"] if r["structures"] != name]


def save_report():
    name = ss.my_new_report.strip()
    my["reports"] = [r for r in my["reports"] if r["name"] != name]
    my["reports"].append({"name": name, "structures": ss.my_report_set, "items": list(ss.rep_items)})
    ss.my_new_report = ""


def run_report(report):
    # its structure set into the sidebar, its contents onto the Report page, made straight away
    use_structures(report["structures"])
    ss.rep_items = list(report["items"])
    ss.rep_auto = True
    ss.go_to = "Report"


def load_report(report):
    ss.rep_items = list(report["items"])


def remove_report(i):
    my["reports"] = my["reports"][:i] + my["reports"][i + 1:]


def uploaded():
    f = ss.get("my_upload")
    if f is None:
        return
    try:
        new = rs.check(json.loads(f.getvalue()))
    except Exception as e:
        ss.my_upload_error = f"{f.name} is not a PLUMB settings file: {e}"
        return
    ss.my_upload_error = ""
    # names in the file replace the same names here
    my["structures"].update(new.get("structures", {}))
    names = [r["name"] for r in new.get("reports", [])]
    my["reports"] = [r for r in my["reports"] if r["name"] not in names] + new.get("reports", [])


# INTRO ##############################################
with intro_box:
    st.caption("Save sets of structures and report contents by name, and run them again later. "
               "Nothing is kept on the server: settings last for this browser session, so download them to keep them, and upload them next time. "
               "The same file runs reports from Python, with plumb.report.run_reports.")

# STRUCTURE SETS #####################################
with sets_box:
    st.write("#### Structure sets")
    if len(my["structures"]) == 0:
        st.caption("None yet.")
    for name, sset in list(my["structures"].items()):
        cols = st.columns([1, 1, 8], vertical_alignment="center")
        cols[0].button("Use", key=f"my_use_{name}", on_click=use_structures, args=(name,), width="stretch", help="Put these structures, chains, locations and highlight in the sidebar")
        cols[1].button("Remove", key=f"my_rm_set_{name}", on_click=remove_structures, args=(name,), width="stretch", help="Also removes the reports that use this set")
        off = len(sset.get("chains_off", [])) + len(sset.get("locations_off", []))
        folder = f" · files from {sset['folder']}" if sset.get("folder") else ""
        lit = f" · highlight {sset['highlight']}" if sset.get("highlight") else ""
        cols[2].markdown(f"**{name}:** {', '.join(sset['codes'])}" + (f" ({off} chains or locations unticked)" if off > 0 else "") + folder + lit)
    if len(ss.get("my_missing", [])) > 0:
        st.warning(f"Not found in the set's folder: {', '.join(ss.my_missing)}. Upload them on Structure Choice. "
                   "The folder is only read when PLUMB runs on your own computer.")
    has_uploads = any(s.startswith("upload:") for s in ss.ls_structures)
    cols = st.columns([3, 3, 2], vertical_alignment="bottom")
    cols[0].text_input("Name", key="my_new_set", placeholder="e.g. Myoglobin states")
    if has_uploads:
        cols[1].text_input("Folder of the uploaded files (optional)", key="my_new_folder", placeholder="e.g. /Users/me/structures",
                           help="Browsers don't tell PLUMB where an uploaded file came from. Give its folder, and the files are read from there by Python, and by PLUMB running on your own computer.")
    cols[2].button("Save current structures", on_click=save_structures, type="primary", width="stretch",
                   disabled=len(ss.ls_structures) == 0 or ss.get("my_new_set", "").strip() == "")
    if has_uploads:
        st.caption("Uploaded structures are saved by name. Without a folder, upload them again before using the set; "
                   "in Python they are also looked for beside the settings file.")

# REPORTS ############################################
with reports_box:
    st.write("#### Reports")
    if len(my["reports"]) == 0:
        st.caption("None yet.")
    for i, report in enumerate(my["reports"]):
        cols = st.columns([1, 1, 1, 7], vertical_alignment="center")
        cols[0].button("Run", key=f"my_run_{i}", on_click=run_report, args=(report,), type="primary", width="stretch", help="Use its structure set and make the report")
        cols[1].button("Load", key=f"my_load_{i}", on_click=load_report, args=(report,), width="stretch", help="Put its contents on the Report page, for the structures in the sidebar")
        cols[2].button("Remove", key=f"my_rm_rep_{i}", on_click=remove_report, args=(i,), width="stretch")
        cols[3].markdown(f"**{report['name']}:** {len(report['items'])} sections, on {report['structures']}")
    items = ss.get("rep_items", [])
    if len(my["structures"]) == 0:
        st.caption("Save a structure set first: a saved report runs on one.")
    elif len(items) == 0:
        st.caption("Add sections on the Report page, then save them here.")
    else:
        cols = st.columns([4, 3, 2], vertical_alignment="bottom")
        cols[0].text_input("Name", key="my_new_report", placeholder="e.g. Iron geometry")
        cols[1].selectbox("On structure set", list(my["structures"]), key="my_report_set")
        cols[2].button(f"Save Report page contents ({len(items)} sections)", on_click=save_report, type="primary", width="stretch",
                       disabled=ss.get("my_new_report", "").strip() == "")

# FILE ###############################################
with file_box:
    st.divider()
    st.write("#### Settings file")
    cols = st.columns([1, 3])
    cols[0].download_button("Download settings", json.dumps(my, indent=2), file_name="plumb_settings.json", mime="application/json", width="stretch")
    cols[1].file_uploader("Upload settings", type=["json"], key="my_upload", on_change=uploaded,
                          help="Structure sets and reports with the same names are replaced")
    if ss.get("my_upload_error", "") != "":
        st.error(ss.my_upload_error)
