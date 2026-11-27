import time
from typing import Dict, Any
from backend.app.graph.state import AgentState
from backend.app.pipeline.engine import extraction_engine

def triage_node(state: AgentState) -> Dict[str, Any]:
    """Triage and categorization agent."""
    email = state["email"]
    analysis = extraction_engine.analyze_email(email)
    
    triage_data = analysis.triage.model_dump()
    tasks_data = [t.model_dump() for t in analysis.tasks]
    calendar_data = analysis.calendar.model_dump()

    trace_event = {
        "agent": "Triage & Classifier",
        "action": "classified_email",
        "data": {
            "urgency": triage_data["urgency"],
            "priority": triage_data["priority"],
            "category": triage_data["category"],
            "rationale": triage_data["rationale"]
        },
        "timestamp": time.time()
    }

    return {
        "triage": triage_data,
        "tasks": tasks_data,
        "calendar": calendar_data,
        "current_step": "triage",
        "trace_events": state.get("trace_events", []) + [trace_event]
    }
