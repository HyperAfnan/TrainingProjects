from pydantic import BaseModel, Field
from .profile import UserProfile
from .question import InterviewQuestion
from .evaluation import AnswerEvaluation


class InterviewTurn(BaseModel):
    question: InterviewQuestion
    answer_text: str
    answer_mode: str = Field(default="text", description='"text" or "voice"')
    evaluation: AnswerEvaluation | None = None


class InterviewSession(BaseModel):
    profile: UserProfile
    turns: list[InterviewTurn] = Field(default_factory=list)
    current_index: int = 0
    phase: str = "setup"
