import streamlit as st

from services.api import ApiError, api_request


@st.fragment
def render_patient_records(state):
    with st.container(border=True):
        st.subheader("Patient records")
        filter_columns = st.columns(2)
        query = filter_columns[0].text_input(
            "Search by name or ID",
            placeholder="Name or ID",
            label_visibility="collapsed",
        )
        minimum_age = filter_columns[1].text_input(
            "Minimum age",
            placeholder="Minimum age",
            label_visibility="collapsed",
        )
        try:
            result = api_request("/api/find", {"query": query, "age": minimum_age})
        except ApiError as error:
            st.error(str(error))
            return

        patients = result["found"]
        if not patients:
            st.write("No patients found.")
        else:
            headers = st.columns([0.6, 1.5, 0.6, 0.9, 2.2, 1.2])
            for column, label in zip(
                headers, ("ID", "Name", "Age", "Status", "Visit history", "")
            ):
                column.markdown(f"**{label}**")

            for patient in patients:
                columns = st.columns([0.6, 1.5, 0.6, 0.9, 2.2, 1.2])
                columns[0].write(patient["pid"])
                columns[1].text(patient["name"])
                columns[2].write(patient["age"])
                columns[3].write("Waiting" if patient["waiting"] else "Treated")
                columns[4].text("\n".join(patient["history"]) or "None yet")
                if not patient["waiting"] and columns[5].button(
                    "Visit again", key=f"visit_again_{patient['pid']}"
                ):
                    st.session_state["revisit_id"] = patient["pid"]
                    st.session_state["revisit_form_version"] += 1
                    st.rerun(scope="app")
