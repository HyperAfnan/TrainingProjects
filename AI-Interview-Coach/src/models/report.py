from pydantic import BaseModel


class FinalReport(BaseModel):
    technical_pct: int
    communication_pct: int
    confidence_pct: int
    overall_pct: int
    strengths: list[str]
    weaknesses: list[str]
    recommendations: list[str]
    summary: str
