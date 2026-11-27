import time
from typing import Dict, Any
from backend.app.config import settings
from backend.app.graph.state import AgentState
from backend.app.unslop.validator import unslop_validator

def critic_node(state: AgentState) -> Dict[str, Any]:
    """Critic & Reflection loop: scores drafts against a 4-point rubric (capped at 2 rounds)."""
    draft = state.get("draft_reply", "")
    conflict = state.get("calendar_conflict", False)
    current_round = state.get("critic_round", 0)
    trace_events = list(state.get("trace_events", []))

    score = 100
    critiques = []

    # 1. Check Unslop Banned Clichés (-30 pts if failed)
    banned = unslop_validator.check_for_banned_phrases(draft)
    if banned:
        score -= 30
        critiques.append(f"Remove banned AI clichés: {', '.join(banned)}")

    # 2. Check Brevity (-20 pts if > 4 sentences)
    sentences = unslop_validator.count_sentences(draft)
    if sentences > 4:
        score -= 20
        critiques.append(f"Draft exceeds 4 sentences ({sentences} found). Condense.")

    # 3. Check Conflict Handling if conflict exists (-25 pts if conflict ignored)
    if conflict and "conflict" not in draft.lower() and "friday" not in draft.lower():
        score -= 25
        critiques.append("Failed to address calendar conflict or propose alternative time slot.")

    # 4. Check Sign-off (-10 pts if missing)
    if "alex" not in draft.lower():
        score -= 10
        critiques.append("Missing user sign-off.")

    passed = score >= settings.CRITIC_PASS_THRESHOLD
    
    # Check max loop cap (Behavior #5: HARD CAP 2 loops)
    if not passed and current_round >= settings.MAX_CRITIC_ROUNDS:
        passed = True
        critiques.append("Reached maximum 2 reflection rounds. Forcing approval gate submission.")

    feedback_text = "; ".join(critiques) if critiques else "Meets executive criteria (brevity, tone, conflict resolution, zero slop)."

    trace_events.append({
        "agent": "Critic & Reflection",
        "action": "critique_evaluated",
        "data": {
            "score": score,
            "pass_threshold": settings.CRITIC_PASS_THRESHOLD,
            "round": current_round + 1,
            "passed": passed,
            "rubric_breakdown": {
                "unslop_cleanliness": 30 if not banned else 0,
                "brevity_adherence": 25 if sentences <= 4 else 5,
                "conflict_resolution": 25 if (not conflict or "conflict" in draft.lower()) else 0,
                "executive_signoff": 20 if "alex" in draft.lower() else 10
            },
            "evaluator_feedback": feedback_text
        },
        "timestamp": time.time()
    })

    return {
        "critic_score": score,
        "critic_feedback": feedback_text,
        "critic_round": current_round + 1,
        "critic_passed": passed,
        "current_step": "critic",
        "trace_events": trace_events
    }
