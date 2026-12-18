import streamlit as st

from services.api import ApiError, api_request
from utils.session import set_flash


def render_registration_form():
    with st.container(border=True):
        st.subheader("Register patient")
        version = st.session_state["register_form_version"]
        with st.form(f"register_patient_{version}"):
            name = st.text_input("Name", key=f"register_name_{version}")
            age = st.text_input("Age", key=f"register_age_{version}")
            severity = st.selectbox(
                "Severity",
                options=[3, 2, 1],
                format_func=lambda value: {
                    3: "Normal (OPD)",
                    2: "Serious (Emergency)",
                    1: "Critical (ICU)",
                }[value],
                key=f"register_severity_{version}",
            )
            problem = st.text_input("Problem", key=f"register_problem_{version}")
            submitted = st.form_submit_button("Register patient", use_container_width=True)

        if not submitted:
            return
        try:
            result = api_request(
                "/api/register",
                {"name": name, "age": age, "severity": str(severity), "problem": problem},
            )
        except ApiError as error:
            st.error(str(error))
            return

        st.session_state["register_form_version"] = version + 1
        set_flash(result["message"])
        st.rerun()


def render_queue_actions(state):
    title, undo_column, serve_column = st.columns([2, 1, 1], vertical_alignment="center")
    title.subheader("Waiting queue")

    if undo_column.button(
        "Undo last action",
        disabled=not state["canUndo"],
        use_container_width=True,
    ):
        try:
            result = api_request("/api/undo", {})
        except ApiError as error:
            st.error(str(error))
            return
        st.session_state["now"] = result["message"]
        set_flash(result["message"])
        st.rerun()

    if serve_column.button(
        "Treat next patient",
        disabled=not state["waiting"],
        use_container_width=True,
    ):
        try:
            result = api_request("/api/serve", {})
        except ApiError as error:
            st.error(str(error))
            return
        patient = result["served"]
        st.session_state["now"] = (
            f"Now treating {patient['name']} (ID {patient['pid']}): {patient['problem']}"
        )
        set_flash(result["message"])
        st.rerun()
