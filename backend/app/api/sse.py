import json
import asyncio
from typing import AsyncGenerator, Dict, Any
from backend.app.graph.workflow import get_compiled_graph

async def event_generator(email: Dict[str, Any], thread_id: str) -> AsyncGenerator[Dict[str, str], None]:
    """
    Streams LangGraph execution updates as structured Server-Sent Events (SSE).
    Event types: plan, agent_start, tool_call, rag_retry, critic_score, conflict_replan, approval_required, done
    """
    graph = get_compiled_graph()
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "email": email,
        "plan": [],
        "current_step": "init",
        "replan_done": False,
        "triage": None,
        "tasks": [],
        "calendar": None,
        "calendar_conflict": False,
        "conflict_details": None,
        "rag_context": [],
        "rag_query": "",
        "rag_retry_count": 0,
        "tone_context": [],
        "draft_reply": "",
        "critic_score": 0,
        "critic_feedback": "",
        "critic_round": 0,
        "critic_passed": False,
        "approval_status": "unread",
        "approval_token": "",
        "edited_draft": None,
        "send_result": None,
        "trace_events": []
    }

    # Initial ping
    subject_text = email.get("subject", "")
    yield {
        "event": "agent_start",
        "data": json.dumps({"agent": "Supervisor", "message": f"Ingesting email: {subject_text}"})
    }
    await asyncio.sleep(0.05)

    seen_events_count = 0

    try:
        # Stream graph node transitions
        for output in graph.stream(initial_state, config=config, stream_mode="updates"):
            for node_name, node_state in output.items():
                if node_name == "__interrupt__":
                    interrupt_tuple = node_state
                    if isinstance(interrupt_tuple, (tuple, list)) and len(interrupt_tuple) > 0:
                        inter = interrupt_tuple[0]
                        val = inter.value if hasattr(inter, "value") else inter
                        yield {
                            "event": "approval_required",
                            "data": json.dumps(val)
                        }
                    return

                if isinstance(node_state, dict):
                    trace_events = node_state.get("trace_events", [])
                    while seen_events_count < len(trace_events):
                        ev = trace_events[seen_events_count]
                        seen_events_count += 1
                        
                        action = ev.get("action", "")
                        data = ev.get("data", {})
                        
                        if action == "plan_generated":
                            yield {"event": "plan", "data": json.dumps(data)}
                        elif action == "conflict_replan_event":
                            yield {"event": "conflict_replan", "data": json.dumps(data)}
                        elif action == "rag_self_correction_triggered":
                            yield {"event": "rag_retry", "data": json.dumps(data)}
                        elif action in ["conflict_detected", "slot_confirmed_available"]:
                            yield {"event": "tool_call", "data": json.dumps(data)}
                        elif action == "critique_evaluated":
                            yield {"event": "critic_score", "data": json.dumps(data)}
                        else:
                            yield {
                                "event": "agent_start",
                                "data": json.dumps({"agent": ev.get("agent"), "action": action, "details": data})
                            }
                        
                        await asyncio.sleep(0.02)

        # If ended normally (e.g. archived)
        snapshot = graph.get_state(config)
        final_status = snapshot.values.get("approval_status", "completed") if snapshot and snapshot.values else "completed"
        yield {
            "event": "done",
            "data": json.dumps({"status": final_status})
        }

    except Exception as e:
        yield {
            "event": "error",
            "data": json.dumps({"error": str(e)})
        }
