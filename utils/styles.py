from pathlib import Path

import streamlit as st


def load_styles():
    styles_path = Path(__file__).resolve().parents[1] / "assets" / "styles.css"
    st.markdown(
        f"<style>{styles_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )
