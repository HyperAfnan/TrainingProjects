from pydantic import BaseModel, Field
from typing import Literal

ExperienceLevel = Literal["0-2 Years", "2-5 Years", "5-8 Years", "8+ Years"]


class UserProfile(BaseModel):
    role: str = Field(..., description="Target job role, e.g. 'Software Engineer'")
    experience: ExperienceLevel
    company: str = Field(..., description="Target company, e.g. 'Google'")
    num_questions: int = Field(default=6, ge=5, le=10)
