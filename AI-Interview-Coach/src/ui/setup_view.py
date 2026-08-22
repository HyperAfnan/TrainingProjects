import streamlit as st
from src.models.profile import UserProfile


def render():
    st.title("AI Interview Coach")
    st.markdown("Practice your interview skills with AI-powered feedback.")

    with st.form("setup_form"):
        role = st.text_input("Target Role", placeholder="e.g. Software Engineer")
        experience = st.selectbox(
            "Experience Level",
            ["0-2 Years", "2-5 Years", "5-8 Years", "8+ Years"],
        )
        company = st.text_input("Target Company", placeholder="e.g. Google")
        num_questions = st.slider("Number of Questions", 5, 10, 6)

        submitted = st.form_submit_button("Start Interview", type="primary")

        if submitted:
            if not role.strip() or not company.strip():
                st.error("Please fill in both role and company.")
                return

            profile = UserProfile(
                role=role.strip(),
                experience=experience,
                company=company.strip(),
                num_questions=num_questions,
            )

            from src.services import interview_service

            session = interview_service.start_session(profile)
            with st.spinner("Generating your interview questions..."):
                interview_service.generate_all_questions(session)

            st.session_state.session = session
            st.rerun()
