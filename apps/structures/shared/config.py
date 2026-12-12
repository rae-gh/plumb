# 2026-12-12	ralcraft	Paths from this file's folder, so streamlit runs from apps/structures
from pathlib import Path
import streamlit as st
from shared import state

APPDIR = str(Path(__file__).resolve().parent.parent) + "/"
STATIC = APPDIR + "static/"
DATADIR = APPDIR + "data/"

def init():
    state.init()
