import streamlit as st
from src.services import interview_service


def render():
    session = st.session_state.session
    profile = session.profile

    st.title("Interview Complete!")
    st.caption(f"{profile.role} @ {profile.company} • {profile.experience}")

    if "final_report" not in st.session_state:
        with st.spinner("Generating your final report..."):
            report = interview_service.build_final_report(session)
            st.session_state.final_report = report
            session.phase = "report"

    report = st.session_state.final_report

    st.markdown("## Performance Metrics")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Technical", f"{report.technical_pct}%")
    c2.metric("Communication", f"{report.communication_pct}%")
    c3.metric("Confidence", f"{report.confidence_pct}%")
    c4.metric("Overall", f"{report.overall_pct}%")

    st.markdown("---")

    st.markdown("## Strengths")
    for s in report.strengths:
        st.markdown(f"✓ {s}")

    st.markdown("## Weaknesses")
    for w in report.weaknesses:
        st.markdown(f"✗ {w}")

    st.markdown("---")

    st.markdown("## Recommendations")
    st.markdown("**Practice:**")
    for r in report.recommendations:
        st.markdown(f"- {r}")

    st.markdown("---")

    st.markdown("## Summary")
    st.write(report.summary)

    st.markdown("---")
    if st.button("Start New Interview", type="primary"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
