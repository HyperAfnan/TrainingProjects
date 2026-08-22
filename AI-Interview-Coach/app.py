import streamlit as st

from src.ui import interview_view, report_view, setup_view

st.set_page_config(page_title="AI Interview Coach")

if "session" not in st.session_state:
    setup_view.render()
elif st.session_state.session.phase == "in_progress":
    interview_view.render()
elif st.session_state.session.phase in ("complete", "report"):
    report_view.render()
