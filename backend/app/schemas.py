from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)


class LoginInput(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class GroupCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str = Field(default="", max_length=2000)


class JoinInput(BaseModel):
    join_code: str = Field(min_length=6, max_length=32)


class QuestionCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    statement: str = Field(min_length=20, max_length=12000)
    difficulty: str = "beginner"
    topic: str = Field(default="Fundamentals", max_length=80)
    tags: list[str] = Field(default_factory=list, max_length=12)
    constraints: str = Field(default="", max_length=4000)
    examples: list[dict] = Field(default_factory=list, max_length=10)
    starter_code: dict = Field(default_factory=dict)
    max_score: int = Field(default=100, ge=1, le=10000)


class PlanInput(BaseModel):
    understanding: str = Field(min_length=5, max_length=2000)
    approach: str = Field(min_length=5, max_length=4000)
    data_structures: list[str] = Field(min_length=1, max_length=12)
    structure_reason: str = Field(min_length=5, max_length=2000)
    time_complexity: str = Field(min_length=1, max_length=80)
    space_complexity: str = Field(min_length=1, max_length=80)
    edge_cases: str = Field(min_length=3, max_length=2000)


class CodeInput(BaseModel):
    language: str = Field(pattern="^(python|c|cpp|java)$")
    source_code: str = Field(min_length=1, max_length=50000)
    stdin: str = Field(default="", max_length=10000)


class HintInput(BaseModel):
    level: int = Field(default=1, ge=1, le=5)


class AssessmentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    question_ids: list[str] = Field(min_length=1, max_length=30)
    duration_minutes: int = Field(ge=1, le=480)
    starts_at: datetime | None = None
    ai_hints_enabled: bool = False

