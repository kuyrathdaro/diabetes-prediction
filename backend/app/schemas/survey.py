from typing import Literal

from pydantic import BaseModel, Field


# Names and limits match frontend/app/utils/models.ts.
class SurveyInput(BaseModel):
    """Answers that need no blood test."""

    age: int = Field(..., ge=18, le=120)
    sex: Literal["female", "male"]
    bmi: float = Field(..., ge=12, le=80)
    general_health: int = Field(..., ge=1, le=5, description="1 = excellent, 5 = poor")
    high_blood_pressure: bool
    high_cholesterol: bool
    heart_disease: bool
    difficulty_walking: bool
    physical_activity: bool
    # Versions trained before NHANES don't use it. All others need it, see MissingAnswer.
    family_history: bool | None = Field(None, description="A parent, brother or sister has diabetes")
