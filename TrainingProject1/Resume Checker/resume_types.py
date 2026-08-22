from pydantic import BaseModel, Field

class Resume(BaseModel):
    ats_score: int = Field("Techincal Score out of 100")
    technical_score: int = Field("ATS Score out of 100")
    communication_score: int = Field("Communication Score out of 100")
    strengths: list[str]
    missing_skills: list[str] = Field([])
    grammer_feedback: str = Field("")