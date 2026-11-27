import time
import uuid
from typing import Dict, Any
from backend.app.graph.state import AgentState
from backend.app.pipeline.engine import extraction_engine
from backend.app.memory.db import get_db_connection

def triage_node(state: AgentState) -> Dict[str, Any]:
    """Triage and categorization agent: extracts classification, tasks, deadlines, and summary."""
    email = state["email"]
    analysis = extraction_engine.analyze_email(email)
    
    triage_data = analysis.triage.model_dump()
    tasks_data = [t.model_dump() for t in analysis.tasks]
    calendar_data = analysis.calendar.model_dump()
    summary_data = analysis.summary.model_dump() if analysis.summary else {}

    # Persist extracted tasks into SQLite for Follow-up Tracking
    conn = get_db_connection()
    cursor = conn.cursor()
    email_id = email.get("id", "unknown")
    now_ts = time.time()
    for task in tasks_data:
        task_id = f"task-{uuid.uuid4().hex[:8]}"
        cursor.execute("""
            INSERT OR REPLACE INTO tasks (id, email_id, description, assignee, due_date, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            task_id,
            email_id,
            task.get("description", "Follow-up required"),
            task.get("assignee", "user"),
            task.get("due_date"),
            task.get("status", "pending"),
            now_ts
        ))
    conn.commit()
    conn.close()

    summary_text = summary_data.get("tldr", "")
    key_points_str = "; ".join(summary_data.get("key_points", []))

    trace_event = {
        "agent": "Triage & Classifier",
        "action": "classified_email",
        "data": {
            "urgency": triage_data["urgency"],
            "priority": triage_data["priority"],
            "category": triage_data["category"],
            "rationale": triage_data["rationale"],
            "summary_tldr": summary_text,
            "key_points": key_points_str,
            "tasks_extracted": len(tasks_data)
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
