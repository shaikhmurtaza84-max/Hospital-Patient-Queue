import streamlit as st

from services.api import ApiError, api_request


@st.fragment
def render_sidebar(places):
    with st.sidebar:
        st.header("Directions from reception")
        destinations = [place for place in places if place != "Reception"]
        destination = st.selectbox(
            "Department", destinations, label_visibility="collapsed"
        )
        if st.button("Show route", key="show_route", use_container_width=True):
            try:
                st.session_state["route"] = api_request("/api/route", {"to": destination})
            except ApiError as error:
                st.error(str(error))
        route = st.session_state["route"]
        if route:
            st.write(" -> ".join(route["path"]) + f" ({route['metres']} m)")
