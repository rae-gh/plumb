# 2026-12-13	ralcraft	Colour rules shared by the Plotly figures and the PDF
import pandas as pd
import plotly.express as px
from plumb.structure import elements

PALETTE = px.colors.qualitative.Dark24
AAS = ["ALA", "ARG", "ASN", "ASP", "CYS", "GLN", "GLU", "GLY", "HIS", "ILE",
       "LEU", "LYS", "MET", "PHE", "PRO", "SER", "THR", "TRP", "TYR", "VAL"]
AA_COLOURS = dict(zip(AAS, PALETTE))
PLUM = "#5b2a5e"
# an empty text value (e.g. no altlocs) is "none": pale grey, see-through and drawn first
BLANK = "none"
BLANK_GREY = "#cccccc"
BLANK_OPACITY = 0.3
NO_VALUE = "no value"
NO_VALUE_COLOUR = "#bbbbbb"
# atom maps: the reference structure, and atoms with no distance to it
REF_GREY = "#c8c8c8"
NO_MATCH_GREY = "#555555"
MATCHED_REF_OPACITY = 0.12
# only the common elements are see-through, so rarer atoms such as S and metals stand out
SEE_THROUGH = ["C", "N", "O"]
ELEMENT_HUES = ["element", "element_from"]
SEQUENTIAL = "viridis"


def is_numeric(df, hue):
    return pd.api.types.is_numeric_dtype(df[hue])


def hue_values(df, hue):
    if is_numeric(df, hue):
        return df[hue]
    return pd.Series([NO_VALUE if pd.isna(v) else (BLANK if v == "" else str(v)) for v in df[hue]], index=df.index)


def structure_colours(df):
    order = sorted({str(v) for v in df["pdb_code"]})
    return {v: PALETTE[i % len(PALETTE)] for i, v in enumerate(order)}


def hue_colours(df, hue):
    # a fixed colour for every text value across all plots; None for numbers, which use a colour scale
    if is_numeric(df, hue):
        return None
    if hue == "pdb_code":
        return structure_colours(df)
    values = set(hue_values(df, hue))
    if hue in ELEMENT_HUES:
        colours = {e: elements.colour(e) for e in values}
    else:
        order = sorted(values - {NO_VALUE, BLANK})
        if hue == "aa":
            colours = {v: AA_COLOURS.get(v, PALETTE[i % len(PALETTE)]) for i, v in enumerate(order)}
        else:
            colours = {v: PALETTE[i % len(PALETTE)] for i, v in enumerate(order)}
    colours[NO_VALUE] = NO_VALUE_COLOUR
    colours[BLANK] = BLANK_GREY
    return colours


def hue_order(colours):
    # blank first, so it is drawn underneath; amino acids in the standard order
    order = sorted(colours, key=lambda v: (v != BLANK, AAS.index(v) if v in AAS else len(AAS), v))
    return order
