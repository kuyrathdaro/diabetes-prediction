from pydantic import BaseModel, Field


class LoginInput(BaseModel):
    password: str = Field(..., max_length=200)


class LiveInput(BaseModel):
    version: str = Field(..., max_length=50)
