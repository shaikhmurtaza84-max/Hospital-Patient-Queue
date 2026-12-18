import streamlit as st

from config import PAGE_TITLE
from utils.text import escape_markdown


def render_header():
    st.title(PAGE_TITLE)
    flash = st.session_state.pop("flash", None)
    if not flash:
        return
    if flash["kind"] == "error":
        st.error(flash["message"])
    else:
        st.success(escape_markdown(flash["message"]))
