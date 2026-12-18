import streamlit as st


@st.cache_data(ttl=300, show_spinner=False)
def queue_counts(severity_values):
    return {
        "waiting": len(severity_values),
        "critical": severity_values.count(1),
        "serious": severity_values.count(2),
    }
