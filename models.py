# models.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict

# --- User & Preference Models ---
class UserPreferences(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    time_availability_hours_per_week: Optional[float] = Field(default=10.0, ge=0)
    preferred_work_style: Optional[str] = Field(default="focused", description="e.g., focused, pomodoro, short-sessions")
    favorite_topics: Optional[List[str]] = []

# --- Perception Layer Models ---
class PerceptionInput(BaseModel):
    raw_user_goal: str
    preferences: UserPreferences
    system_prompt: str

class PerceptionOutput(BaseModel):
    inferred_goal: str
    constraints: List[str]
    keywords: List[str]
    target_deadline: Optional[str] = None
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)

# --- Memory Models ---
class MemoryRecord(BaseModel):
    task_id: str
    goal: str
    preferences: UserPreferences
    timestamp: str
    plan_summary: Optional[str]

# --- Decision Models ---
class DecisionInput(BaseModel):
    perception: PerceptionOutput
    memory_summary: Optional[Dict] = {}
class DecisionOutput(BaseModel):
    strategy: str  # e.g., "waterfall", "agile", "iterative"
    require_clarification: bool = False
    clarification_questions: List[str] = []
    estimated_total_hours: float = 0.0
    milestones: List[str] = []

# --- Action Models ---
class ActionInput(BaseModel):
    decision: DecisionOutput
    perception: PerceptionOutput
class TaskStep(BaseModel):
    id: str
    title: str
    description: str
    estimated_hours: float
    depends_on: Optional[List[str]] = []
class FinalPlan(BaseModel):
    task_id: str
    title: str
    steps: List[TaskStep]
    milestones: List[str]
    total_estimated_hours: float
    verification_checks: List[str]
    output_format: str = "application/json"
