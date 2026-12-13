# 2026-12-13	ralcraft	Report settings: named structure sets and reports, as a dict or JSON
# 2026-12-13	ralcraft	Structure sets may hold residues to highlight
import json
from plumb.report import highlight as hl

VERSION = 1
TYPES = ["ramachandran", "engh_huber", "correlation", "contact", "atom_map"]
SHOW = ["All", "Each"]
VIEWS = ["xy", "yz", "zx", "3D"]

# what each report item may hold, with its default
ITEM_DEFAULTS = {
    "ramachandran": {"show": SHOW, "hue": "pdb_code"},
    "engh_huber": {"show": SHOW, "measures": ["N:CA"]},
    "correlation": {"show": SHOW, "x": None, "y": None, "hue_all": "pdb_code", "hue_each": "aa", "measures": []},
    "contact": {"show": SHOW, "measure": None, "hue_all": "pdb_code", "hue_each": "distance"},
    "atom_map": {"show": SHOW, "views": ["xy", "yz", "zx"], "hue_all": "ca_dist", "hue_each": "element"},
}
REQUIRED = {"correlation": ["x", "y"], "contact": ["measure"]}


def empty():
    return {"plumb_settings": VERSION, "structures": {}, "reports": []}


def load(path):
    with open(path) as f:
        return check(json.load(f))


def save(settings, path):
    with open(path, "w") as f:
        json.dump(check(settings), f, indent=2)


def check(settings):
    if settings.get("plumb_settings") != VERSION:
        raise ValueError(f"not PLUMB settings version {VERSION}: plumb_settings is {settings.get('plumb_settings')}")
    for name, sset in settings.get("structures", {}).items():
        if len(sset.get("codes", [])) == 0:
            raise ValueError(f"structure set {name} has no codes")
        hl.parse(sset.get("highlight", ""))
    for report in settings.get("reports", []):
        name = report.get("name", "")
        if report.get("structures") not in settings.get("structures", {}):
            raise ValueError(f"report {name}: structure set {report.get('structures')} is not in structures")
        for item in report.get("items", []):
            kind = item.get("type")
            if kind not in TYPES:
                raise ValueError(f"report {name}: type {kind} is not one of {', '.join(TYPES)}")
            for key in REQUIRED.get(kind, []):
                if not item.get(key):
                    raise ValueError(f"report {name}: {kind} needs {key}")
            for s in item.get("show", []):
                if s not in SHOW:
                    raise ValueError(f"report {name}: show {s} is not All or Each")
    return settings


def with_defaults(item):
    return dict(ITEM_DEFAULTS[item["type"]], **item)


def structure_set(settings, name):
    sset = settings["structures"][name]
    return sset["codes"], set(sset.get("chains_off", [])), set(sset.get("locations_off", []))


def highlight(settings, name):
    return settings["structures"][name].get("highlight", "")


def report(settings, name):
    for r in settings["reports"]:
        if r["name"] == name:
            return r
    raise ValueError(f"no report called {name}")
