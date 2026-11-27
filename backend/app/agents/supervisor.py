import time
from typing import Dict, Any, List
from backend.app.graph.state import AgentState

def supervisor_planner_node(state: AgentState) -> Dict[str, Any]:
    """Supervisor & Orchestrator: formulates initial execution DAG and manages re-planning."""
    triage = state.get("triage", {})
    calendar_conflict = state.get("calendar_conflict", False)
    conflict_details = state.get("conflict_details", {})
    trace_events = list(state.get("trace_events", []))
    
    category = triage.get("category", "")
    urgency = triage.get("urgency", 3)
    
    # 1. Re-planning trigger on Calendar Conflict
    if calendar_conflict and conflict_details and not state.get("replan_done", False):
        trace_events.append({
            "agent": "Supervisor (Orchestrator)",
            "action": "conflict_replan_event",
            "data": {
                "trigger": f"Calendar hold overlap on {conflict_details.get('conflict_time')}",
                "replan_strategy": "Insert counter-proposal step: offer alternate available window (Friday at 10:00 AM) while keeping pitch deck metric review obligations intact.",
                "updated_pipeline": ["drafter", "critic", "approval_gate"]
            },
            "timestamp": time.time()
        })
        return {
            "replan_done": True,
            "current_step": "supervisor_replan",
            "trace_events": trace_events
        }

    # 2. Initial Dynamic Plan Emission
    if category in ["Newsletter", "Spam"]:
        plan = ["triage", "archive"]
        trace_events.append({
            "agent": "Supervisor (Orchestrator)",
            "action": "plan_generated",
            "data": {
                "complexity": "Low (Informational / Bulk)",
                "plan_dag": plan,
                "rationale": "Non-actionable message. Routing directly to archive/ignore to conserve compute."
            },
            "timestamp": time.time()
        })
    else:
        plan = ["triage", "rag", "calendar", "drafter", "critic", "approval"]
        trace_events.append({
            "agent": "Supervisor (Orchestrator)",
            "action": "plan_generated",
            "data": {
                "complexity": f"High (Urgency: {urgency}/5, VIP Executive)",
                "plan_dag": plan,
                "rationale": "Executive request requiring context retrieval, conflict resolution, tone modeling, and strict human approval."
            },
            "timestamp": time.time()
        })

    return {
        "plan": plan,
        "replan_done": False,
        "current_step": "supervisor_plan",
        "trace_events": trace_events
    }
