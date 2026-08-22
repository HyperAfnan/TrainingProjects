import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from src.models.evaluation import AnswerEvaluation
from src.models.question import InterviewQuestionSet
from src.models.report import FinalReport
from src.prompts import EVALUATION_PROMPT, QUESTION_SET_PROMPT, REPORT_PROMPT

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def build_chat_model(temperature: float = 0.6) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=temperature,
    )


_question_model = build_chat_model(temperature=0.7)
_evaluation_model = build_chat_model(temperature=0.2)
_report_model = build_chat_model(temperature=0.3)

question_set_chain = QUESTION_SET_PROMPT | _question_model.with_structured_output(InterviewQuestionSet)
evaluation_chain = EVALUATION_PROMPT | _evaluation_model.with_structured_output(AnswerEvaluation)
report_chain = REPORT_PROMPT | _report_model.with_structured_output(FinalReport)
