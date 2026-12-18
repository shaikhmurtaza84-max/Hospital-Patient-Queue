import streamlit as st

from config import PAGE_TITLE
from utils.session import initialize_session
from utils.styles import load_styles
from views.dashboard import render_dashboard

st.set_page_config(page_title=PAGE_TITLE, layout="wide")
initialize_session()
load_styles()
render_dashboard()
