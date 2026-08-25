from pydantic import BaseModel
from typing import Optional


class Finding(BaseModel):
    title: str
    category: str
    severity: str
    confidence: float

    file: Optional[str] = None
    line: Optional[int] = None

    explanation: str
    impact: str
    recommendation: str