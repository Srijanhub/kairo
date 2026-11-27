import time
from typing import Dict, Any
from backend.app.graph.state import AgentState
from backend.app.tools.mcp_calendar import check_calendar_conflict

def calendar_node(state: AgentState) -> Dict[str, Any]:
    """Calendar agent: checks conflicts via MCP tool and triggers re-planning."""
    calendar_data = state.get("calendar", {})
    trace_events = list(state.get("trace_events", []))
    
    meeting_requested = calendar_data.get("meeting_requested", False)
    slot = calendar_data.get("requested_slot")
    
    if not meeting_requested or not slot:
        return {
            "calendar_conflict": False,
            "conflict_details": None,
            "current_step": "calendar",
            "trace_events": trace_events
        }

    # Tool call via MCP calendar helper
    conflict_result = check_calendar_conflict(slot)
    
    if conflict_result["has_conflict"]:
        trace_events.append({
            "agent": "Calendar & Follow-up (MCP)",
            "action": "conflict_detected",
            "data": {
                "requested_time": slot,
                "conflict_with": conflict_result["conflicting_event"],
                "conflict_slot": conflict_result["conflict_time"],
                "autonomous_action": f"Flagged calendar overlap. Proposed alternate open window: {conflict_result['proposed_alternative']}"
            },
            "timestamp": time.time()
        })
        return {
            "calendar_conflict": True,
            "conflict_details": conflict_result,
            "current_step": "calendar",
            "trace_events": trace_events
        }
    else:
        trace_events.append({
            "agent": "Calendar & Follow-up (MCP)",
            "action": "slot_confirmed_available",
            "data": {
                "slot": slot,
                "status": "No overlapping calendar holds"
            },
            "timestamp": time.time()
        })
        return {
            "calendar_conflict": False,
            "conflict_details": None,
            "current_step": "calendar",
            "trace_events": trace_events
        }
