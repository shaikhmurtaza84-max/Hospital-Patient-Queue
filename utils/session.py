import streamlit as st


def initialize_session():
    defaults = {
        "flash": None,
        "now": "No patient has been called yet.",
        "route": None,
        "register_form_version": 0,
        "revisit_id": None,
        "revisit_form_version": 0,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def set_flash(message, kind="success"):
    st.session_state["flash"] = {"kind": kind, "message": message}
