from pydantic import BaseModel, Field


class AnswerEvaluation(BaseModel):
    communication_score: int = Field(..., ge=0, le=100)
    technical_score: int = Field(..., ge=0, le=100)
    confidence_score: int = Field(..., ge=0, le=100)
    overall_score: int = Field(..., ge=0, le=100)
    feedback: str = Field(..., description="Constructive, specific critique of the answer")
    better_answer: str = Field(..., description="An improved model answer")
    topics_to_improve: list[str] = Field(default_factory=list)
