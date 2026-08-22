import streamlit as st

from src.services import interview_service, stt_service, tts_service


def _render_scores(evaluation):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Communication", f"{evaluation.communication_score}%")
    c2.metric("Technical", f"{evaluation.technical_score}%")
    c3.metric("Confidence", f"{evaluation.confidence_score}%")
    c4.metric("Overall", f"{evaluation.overall_score}%")

    st.markdown("### Feedback")
    st.write(evaluation.feedback)

    with st.expander("Model Answer"):
        st.write(evaluation.better_answer)

    if evaluation.topics_to_improve:
        st.markdown("**Topics to improve:**")
        for topic in evaluation.topics_to_improve:
            st.markdown(f"- {topic}")


def _handle_submit(session, answer_text, mode):
    with st.spinner("Evaluating your answer..."):
        evaluation = interview_service.submit_answer(session, answer_text, mode)
    st.session_state.evaluation = evaluation


def render():
    session = st.session_state.session
    profile = session.profile
    turn = session.turns[session.current_index]
    question = turn.question

    st.title("AI Interview Coach")
    st.caption(f"{profile.role} @ {profile.company} • {profile.experience}")

    progress = (session.current_index + 1) / profile.num_questions
    st.progress(progress, text=f"Question {session.current_index + 1} of {profile.num_questions}")

    if "tts_cache" not in st.session_state:
        st.session_state.tts_cache = {}

    tts_key = f"q{session.current_index}_{question.index}"
    if tts_key not in st.session_state.tts_cache:
        audio_bytes = tts_service.synthesize(question.text)
        st.session_state.tts_cache[tts_key] = audio_bytes

    st.audio(st.session_state.tts_cache[tts_key], format="audio/mp3")

    st.markdown(f"### Q{session.current_index + 1}: {question.text}")
    st.caption(f"Category: {question.category.replace('_', ' ').title()}")

    evaluation = st.session_state.get("evaluation")

    if evaluation is None:
        mode = st.radio("Answer mode", ["Text", "Voice"], horizontal=True, key="answer_mode")

        if mode == "Text":
            answer = st.text_area("Your answer", height=150, key="text_answer")
            if st.button("Submit Answer", type="primary", key="submit_text"):
                if answer.strip():
                    _handle_submit(session, answer.strip(), "text")
                    st.rerun()
                else:
                    st.warning("Please enter your answer.")

        else:
            try:
                from streamlit_mic_recorder import mic_recorder
                audio = mic_recorder(
                    start_prompt="Start Recording",
                    stop_prompt="Stop Recording",
                    just_once=True,
                    use_container_width=True,
                    key=f"mic_{session.current_index}",
                )
                if audio:
                    audio_bytes = audio.get("bytes") if isinstance(audio, dict) else audio
                    if audio_bytes:
                        with st.spinner("Transcribing..."):
                            transcript = stt_service.transcribe(audio_bytes)
                        st.session_state.voice_transcript = transcript or ""
                        st.rerun()

                transcript = st.session_state.get("voice_transcript", "")
                if transcript:
                    edited = st.text_area("Review transcript", value=transcript, height=150, key="voice_transcript_edit")
                    if st.button("Submit Answer", type="primary", key="submit_voice"):
                        if edited.strip():
                            _handle_submit(session, edited.strip(), "voice")
                            st.session_state.voice_transcript = ""
                            st.rerun()
                        else:
                            st.warning("Please enter your answer.")

            except ImportError:
                st.error("Voice recording requires `streamlit-mic-recorder`. Using text mode only.")
    else:
        _render_scores(evaluation)

        all_done = interview_service.is_complete(session)
        next_label = "See Final Report →" if all_done else "Next Question →"
        if st.button(next_label, type="primary"):
            st.session_state.evaluation = None

            if all_done:
                session.phase = "complete"
            else:
                interview_service.advance_question(session)

            st.rerun()
