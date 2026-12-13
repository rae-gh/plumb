# 2026-12-12	ralcraft	Examples page, moved from Structure Choice
# 2026-12-12	ralcraft	Comparing structures: seven X-ray series
# 2026-12-13	ralcraft	BRCA1 example opens Ramachandran
# 2026-12-13	ralcraft	Try Iron described as a report
import streamlit as st
from shared import config as cfg
from shared import header as hd
from shared import state

st.set_page_config(page_title="PLUMB", page_icon=cfg.STATIC + "plumcrop.png", layout="wide")
hd.header("Examples")
cfg.init()

EXAMPLES = [
    ("BRCA1", "Its AlphaFold model with the experimental structures of its RING (1JM7) and BRCT (1JNX) domains, on Ramachandran.", state.load_sample),
    ("Iron", "The protein atoms holding the iron in three iron-sulphur proteins (5D8V, 4U9H, 5JSK), as a contact map report.", state.load_iron),
    ("Cytochrome c", "The CA contact map of 1HRC, the example in Bittrich et al. (2019), on Contact Map.", state.load_cytc),
]

st.write("New to PLUMB? Each example replaces your structures and opens a page with its results.")
for name, text, load in EXAMPLES:
    cols = st.columns([1, 4], vertical_alignment="center")
    cols[0].button(f"Try {name}", on_click=load, width="stretch", key=f"ex_{name}")
    cols[1].markdown(f"**{name}:** {text}")

st.write("#### Comparing structures")
st.write("Series of X-ray structures of one protein in different states, for looking at differences. Each opens Atom Map, superposed onto the first entry and coloured by CA distance. "
         "The descriptions say what the original papers report; PLUMB has not checked them.")
for name, codes, text in state.ENSEMBLES:
    cols = st.columns([1, 4], vertical_alignment="center")
    cols[0].button(f"Try {name}", on_click=state.load_ensemble, args=(codes,), width="stretch", key=f"ens_{name}")
    cols[1].markdown(f"**{name}** ({', '.join(c.upper() for c in codes)}): {text}")

st.divider()
st.caption("Full references are on the [Citations](/Cite) page.")
