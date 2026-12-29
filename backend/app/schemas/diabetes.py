from pydantic import BaseModel, Field, ConfigDict

# Limits match frontend/app/utils/fields.ts.
class DiabetesInput(BaseModel):
    model_config = ConfigDict(coerce_numbers_to_str=True)

    Pregnancies: int = Field(..., alias="pregnancies", ge=0, le=20)
    Glucose: int = Field(..., alias="glucose", ge=40, le=300)
    BloodPressure: int = Field(..., alias="blood_pressure", ge=20, le=200)
    # Often not measured. When missing, the model uses 0, as the training data does.
    SkinThickness: int | None = Field(None, alias="skin_thickness", ge=1, le=100)
    Insulin: int | None = Field(None, alias="insulin", ge=1, le=900)
    BMI: float = Field(..., alias="bmi", ge=10, le=80)
    DiabetesPedigreeFunction: float = Field(..., alias="diabetes_pedigree", ge=0.05, le=2.5)
    Age: int = Field(..., alias="age", ge=18, le=120)