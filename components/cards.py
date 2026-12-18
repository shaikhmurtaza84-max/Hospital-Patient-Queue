import streamlit as st

from config import LEVELS
from utils.cache import queue_counts
from utils.text import escape_markdown


def render_summary(waiting):
    severities = tuple(patient["severity"] for patient in waiting)
    counts = queue_counts(severities)
    columns = st.columns(3)
    columns[0].metric("waiting", counts["waiting"])
    columns[1].metric("critical", counts["critical"])
    columns[2].metric("serious", counts["serious"])


def render_waiting_queue(state):
    with st.container(border=True):
        if state["waiting"]:
            for index, patient in enumerate(state["waiting"]):
                with st.container(border=True):
                    token_column, details_column, status_column = st.columns([1, 4, 2])
                    token_column.markdown(f"### {patient['token']}")
                    details_column.markdown(
                        f"**{escape_markdown(patient['name'])}**, {patient['age']}"
                    )
                    details_column.text(patient["problem"])
                    status_column.write(LEVELS[patient["severity"]])
                    if index == 0:
                        status_column.caption("Next")
        else:
            st.write("The queue is empty. Register a patient to begin.")

        st.info(escape_markdown(st.session_state["now"]))
