"""Data models for progress, curriculum, and sessions."""
from typing import Any

from pydantic import BaseModel, Field


class OnboardingInput(BaseModel):
    topic: str
    goal: str
    level: str = "beginner"  # beginner | intermediate | advanced
    hours_per_week: float = 2.0


class DiagnosticAnswer(BaseModel):
    question_id: str
    answer: str


class Concept(BaseModel):
    id: str
    title: str
    description: str = ""


class Module(BaseModel):
    id: str
    title: str
    concepts: list[Concept] = Field(default_factory=list)
    order: int = 0


class Curriculum(BaseModel):
    modules: list[Module] = Field(default_factory=list)
    generated_at: str = ""


class QuizQuestion(BaseModel):
    id: str
    type: str = "mcq"  # mcq | open
    question: str
    options: list[str] = Field(default_factory=list)
    correct_index: int | None = None
    correct_answer: str = ""  # for open-ended


class QuizResult(BaseModel):
    session_id: str
    questions: list[QuizQuestion] = Field(default_factory=list)
    answers: list[str] = Field(default_factory=list)
    scores: list[float] = Field(default_factory=list)
    weak_concepts: list[str] = Field(default_factory=list)


class UserProgress(BaseModel):
    user_id: str
    topic: str = ""
    goal: str = ""
    level: str = "beginner"
    hours_per_week: float = 2.0
    diagnostic_answers: dict[str, str] = Field(default_factory=dict)
    curriculum: Curriculum | None = None
    completed_module_ids: list[str] = Field(default_factory=list)
    completed_concept_ids: list[str] = Field(default_factory=list)
    knowledge_gaps: list[str] = Field(default_factory=list)
    quiz_history: list[dict[str, Any]] = Field(default_factory=list)
    session_count: int = 0
    total_time_minutes: float = 0.0
