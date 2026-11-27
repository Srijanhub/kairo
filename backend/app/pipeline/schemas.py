from typing import List, Optional, Literal
from pydantic import BaseModel, Field

class TriageResult(BaseModel):
    """Classification, urgency scoring, and explainability."""
    urgency: int = Field(ge=1, le=5, description="Urgency score from 1 (low/fyi) to 5 (immediate executive attention)")
    priority: Literal["low", "medium", "high", "urgent", "critical"] = Field(description="Operational priority level")
    category: Literal[
        "VIP", 
        "Meeting Request", 
        "Action Required", 
        "Billing", 
        "Engineering", 
        "Newsletter", 
        "Ambiguous", 
        "Spam"
    ] = Field(description="Categorical taxonomy of the email")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score of classification")
    rationale: str = Field(description="Clear 1-2 sentence explainable reason for priority and category assignment")
    suggested_action: Literal[
        "full_agent_workflow", 
        "quick_reply", 
        "calendar_schedule", 
        "read_and_archive", 
        "ignore"
    ] = Field(description="Recommended execution path for the Supervisor")

class TaskItem(BaseModel):
    """An atomic obligation or action item extracted from the email."""
    description: str = Field(description="Precise description of the task or obligation")
    assignee: Literal["user", "sender", "third_party", "mutual"] = Field(
        default="user", 
        description="Who is responsible for executing this task"
    )
    due_date: Optional[str] = Field(
        default=None, 
        description="ISO-8601 normalized deadline if explicitly stated or inferred (e.g. 2026-11-28T17:00:00Z)"
    )
    is_explicit_commitment: bool = Field(
        default=False, 
        description="Whether this represents a legally binding or hard executive commitment"
    )
    status: Literal["pending", "in_progress", "completed"] = Field(
        default="pending", 
        description="Current tracking status"
    )

class CalendarIntent(BaseModel):
    """Meeting negotiation, scheduling requests, and conflict requirements."""
    meeting_requested: bool = Field(description="Whether the email requests a meeting, call, or reschedule")
    requested_slot: Optional[str] = Field(
        default=None, 
        description="Specific requested time slot in natural or ISO format (e.g. 'Thursday at 2:00 PM')"
    )
    duration_minutes: int = Field(default=30, description="Requested or assumed duration in minutes")
    attendees: List[str] = Field(default_factory=list, description="List of proposed participant names or emails")
    meeting_topic: Optional[str] = Field(default=None, description="Objective or agenda for the meeting")

class EmailSummary(BaseModel):
    """Thread summarization and key takeaways."""
    tldr: str = Field(description="Crisp 1-2 sentence executive summary of the email content")
    key_points: List[str] = Field(description="Key decisions, questions, or updates as concise bullet points")
    entities_mentioned: List[str] = Field(default_factory=list, description="Key people, metrics, dates, companies mentioned")

class EmailAnalysisResult(BaseModel):
    """Complete aggregated output of the extraction pipeline."""
    email_id: str
    triage: TriageResult
    tasks: List[TaskItem] = Field(default_factory=list)
    calendar: CalendarIntent
    summary: EmailSummary
