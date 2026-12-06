
import streamlit as st
from shared import state

APPDIR = "apps/structures/"
STATIC = APPDIR + "static/"
DATADIR = APPDIR + "data/"

def init():
    state.init()
