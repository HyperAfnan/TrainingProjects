from pydantic import BaseModel, Field
from typing import Literal


class InterviewQuestion(BaseModel):
    index: int
    category: Literal["technical", "behavioral", "system_design", "communication"]
    text: str = Field(..., description="The interview question shown to the user")


class InterviewQuestionSet(BaseModel):
    questions: list[InterviewQuestion] = Field(
        ..., description="Ordered list of interview questions, one per position"
    )
