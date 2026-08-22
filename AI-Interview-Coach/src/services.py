import base64
import io

from gtts import gTTS
from langchain_core.messages import HumanMessage

from src.main import (
    build_chat_model,
    evaluation_chain,
    question_set_chain,
    report_chain,
)
from src.models.evaluation import AnswerEvaluation
from src.models.profile import UserProfile
from src.models.question import InterviewQuestion
from src.models.report import FinalReport
from src.models.session import InterviewSession, InterviewTurn


class InterviewService:
    @staticmethod
    def start_session(profile: UserProfile) -> InterviewSession:
        return InterviewSession(profile=profile, phase="in_progress")

    @staticmethod
    def generate_all_questions(session: InterviewSession) -> list[InterviewQuestion]:
        result = question_set_chain.invoke({
            "company": session.profile.company,
            "role": session.profile.role,
            "experience": session.profile.experience,
            "num_questions": session.profile.num_questions,
        })

        questions = result.questions

        if len(questions) > session.profile.num_questions:
            questions = questions[:session.profile.num_questions]

        if len(questions) < session.profile.num_questions:
            raise ValueError(
                f"Expected {session.profile.num_questions} questions but got {len(questions)}"
            )

        for i, q in enumerate(questions):
            q.index = i + 1

        session.turns = [
            InterviewTurn(question=q, answer_text="", answer_mode="text")
            for q in questions
        ]

        return questions

    @staticmethod
    def submit_answer(session: InterviewSession, answer_text: str, mode: str) -> AnswerEvaluation:
        current_turn = session.turns[session.current_index]

        result: AnswerEvaluation = evaluation_chain.invoke({
            "company": session.profile.company,
            "role": session.profile.role,
            "experience": session.profile.experience,
            "question": current_turn.question.text,
            "answer": answer_text,
        })

        current_turn.answer_text = answer_text
        current_turn.answer_mode = mode
        current_turn.evaluation = result

        return result

    @staticmethod
    def is_complete(session: InterviewSession) -> bool:
        evaluated = sum(1 for t in session.turns if t.evaluation is not None)
        return evaluated >= session.profile.num_questions

    @staticmethod
    def advance_question(session: InterviewSession):
        session.current_index += 1

    @staticmethod
    def build_final_report(session: InterviewSession) -> FinalReport:
        parts = []
        for t in session.turns:
            if t.evaluation:
                parts.append(
                    f"Q{t.question.index} [{t.question.category}]: {t.question.text}\n"
                    f"Answer: {t.answer_text}\n"
                    f"Scores — Communication: {t.evaluation.communication_score}, "
                    f"Technical: {t.evaluation.technical_score}, "
                    f"Confidence: {t.evaluation.confidence_score}, "
                    f"Overall: {t.evaluation.overall_score}"
                )

        result: FinalReport = report_chain.invoke({
            "company": session.profile.company,
            "role": session.profile.role,
            "experience": session.profile.experience,
            "session_summary": "\n\n".join(parts),
        })
        return result


class STTService:
    def __init__(self):
        self._model = build_chat_model(temperature=0.0)

    def transcribe(self, audio_bytes: bytes, mime_type: str = "audio/wav") -> str:
        b64_audio = base64.b64encode(audio_bytes).decode("utf-8")

        message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": (
                        "Transcribe the following audio verbatim. "
                        "Return ONLY the transcribed text, nothing else. "
                        "If the audio is unclear or silent, return an empty string."
                    ),
                },
                {
                    "type": "media",
                    "mime_type": mime_type,
                    "data": b64_audio,
                },
            ]
        )

        response = self._model.invoke([message])
        text = self._extract_text(response.content)
        result = text.strip()
        return result

    @staticmethod
    def _extract_text(content, _depth: int = 0) -> str:
        if content is None:
            return ""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "".join( STTService._extract_text(item, _depth + 1) for item in content)
        if isinstance(content, dict):
            return STTService._extract_text(content.get("text"), _depth + 1)

        return str(content)


class TTSService:
    @staticmethod
    def synthesize(text: str) -> bytes:
        buffer = io.BytesIO()
        tts = gTTS(text=text, lang="en")
        tts.write_to_fp(buffer)
        buffer.seek(0)
        return buffer.read()


interview_service = InterviewService()
stt_service = STTService()
tts_service = TTSService()
