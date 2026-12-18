import streamlit as st

from config import SEVERITY_OPTIONS
from services.api import ApiError, api_request
from utils.session import set_flash
from utils.text import escape_markdown


def render_revisit_dialog(patient):
    @st.dialog(f"Return visit: {escape_markdown(patient['name'])}")
    def revisit_dialog():
        version = st.session_state["revisit_form_version"]
        with st.form(f"revisit_patient_{patient['pid']}_{version}"):
            severity = st.selectbox(
                "Severity",
                options=[3, 2, 1],
                format_func=lambda value: SEVERITY_OPTIONS[value],
                key=f"revisit_severity_{patient['pid']}_{version}",
            )
            problem = st.text_input(
                "Problem",
                key=f"revisit_problem_{patient['pid']}_{version}",
            )
            submitted = st.form_submit_button("Add to queue")

        if st.button("Cancel"):
            st.session_state["revisit_id"] = None
            st.rerun()
        if not submitted:
            return

        try:
            result = api_request(
                "/api/revisit",
                {
                    "pid": str(patient["pid"]),
                    "severity": str(severity),
                    "problem": problem,
                },
            )
        except ApiError as error:
            st.session_state["revisit_id"] = None
            set_flash(str(error), kind="error")
            st.rerun()

        st.session_state["revisit_id"] = None
        st.session_state["revisit_form_version"] = version + 1
        set_flash(result["message"])
        st.rerun()

    revisit_dialog()
