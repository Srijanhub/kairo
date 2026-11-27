from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    """LangGraph shared state across all agents and human-in-the-loop nodes."""
    email: Dict[str, Any]
    plan: List[str]
    current_step: str
    replan_done: bool
    triage: Optional[Dict[str, Any]]
    tasks: List[Dict[str, Any]]
    calendar: Optional[Dict[str, Any]]
    calendar_conflict: bool
    conflict_details: Optional[Dict[str, Any]]
    rag_context: List[Dict[str, Any]]
    rag_query: str
    rag_retry_count: int
    tone_context: List[Dict[str, Any]]
    draft_reply: str
    critic_score: int
    critic_feedback: str
    critic_round: int
    critic_passed: bool
    approval_status: str  # "pending", "approved", "rejected", "edited"
    approval_token: str
    edited_draft: Optional[str]
    send_result: Optional[Dict[str, Any]]
    trace_events: List[Dict[str, Any]]
