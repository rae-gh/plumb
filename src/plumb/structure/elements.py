# 2026-12-12	ralcraft	Standard element colours and sizes scaled by atomic weight
import math
import gemmi

COLOURS = {"H": "white", "C": "black", "N": "#3050f8", "O": "#ff0d0d", "S": "#ffff30", "P": "#ff8000",
           "FE": "#e06633", "ZN": "#7d80b0", "MG": "#8aff00", "CA": "#3dff00", "CL": "#1ff01f",
           "NA": "#ab5cf2", "K": "#8f40d4", "SE": "#ffa100"}
OTHER = "#ff1493"


def colour(element):
    return COLOURS.get(str(element).upper(), OTHER)


def size(element, base=3.0):
    weight = gemmi.Element(str(element)).weight
    if weight == 0:
        weight = 12.0
    return round(base * (0.7 + 0.3 * math.sqrt(weight / 12.0)), 2)
