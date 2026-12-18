import streamlit as st

from components.cards import render_summary, render_waiting_queue
from components.forms import render_queue_actions, render_registration_form
from components.header import render_header
from components.modals import render_revisit_dialog
from components.sidebar import render_sidebar
from components.tables import render_patient_records
from config import LOAD_ERROR
from services.api import ApiError, api_request


def render_dashboard():
    with st.spinner(" "):
        try:
            state = api_request("/api/state")
        except ApiError:
            st.error(LOAD_ERROR)
            st.stop()

    render_header()
    render_summary(state["waiting"])
    render_sidebar(tuple(state["places"]))

    register_column, queue_column = st.columns([1, 2], gap="large")
    with register_column:
        render_registration_form()
    with queue_column:
        with st.container(border=True):
            render_queue_actions(state)
            render_waiting_queue(state)

    render_patient_records(state)
    revisit_id = st.session_state["revisit_id"]
    if revisit_id is not None:
        patient = next(
            (item for item in state["patients"] if item["pid"] == revisit_id),
            None,
        )
        if patient is not None:
            render_revisit_dialog(patient)
