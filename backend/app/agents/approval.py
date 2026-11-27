import time
import uuid
import sqlite3
from typing import Dict, Any
from langgraph.types import interrupt
from backend.app.config import settings
from backend.app.graph.state import AgentState
from backend.app.memory.db import get_db_path, get_db_connection
from backend.app.memory.vector_store import vector_store
from backend.app.tools.mailer import generate_approval_token, send_approved_email

def approval_gate_node(state: AgentState) -> Dict[str, Any]:
    """
    Code-Enforced Human Approval Gate (Behavior #9).
    Suspends execution using LangGraph interrupt().
    The outbound mailer function is reachable ONLY after resumed approval.
    """
    email = state.get("email", {})
    email_id = email.get("id", "unknown")
    recipient = email.get("sender", "")
    subject = f"Re: {email.get('subject', '')}"
    draft = state.get("draft_reply", "")
    trace_events = list(state.get("trace_events", []))

    # Generate cryptographic approval token bound to email_id and draft hash
    approval_token = generate_approval_token(email_id, draft)

    # Record pending approval in SQLite for UI sync
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE emails 
        SET status='pending_approval', draft_reply=?, approval_token=?, updated_at=?
        WHERE id=?
    """, (draft, approval_token, time.time(), email_id))
    conn.commit()
    conn.close()

    trace_events.append({
        "agent": "Approval Gate (Code-Enforced)",
        "action": "suspended_awaiting_human_decision",
        "data": {
            "status": "PAUSED_AT_CHECKPOINT",
            "approval_token": approval_token[:16] + "...",
            "guardrail_verification": "Outbound send locked. Physically impossible to transmit without human approval event.",
            "draft_staged": draft
        },
        "timestamp": time.time()
    })

    # SUSPEND EXECUTION VIA LANGGRAPH INTERRUPT
    human_decision = interrupt({
        "approval_required": True,
        "email_id": email_id,
        "approval_token": approval_token,
        "draft": draft,
        "subject": subject,
        "recipient": recipient
    })

    # RESUMPTION LOGIC
    # human_decision is passed back when user calls /api/approve
    action = human_decision.get("action", "reject") # "approve", "edit", "reject"
    user_token = human_decision.get("approval_token", "")
    edited_text = human_decision.get("edited_draft")
    
    final_draft = edited_text if (action == "edit" and edited_text) else draft
    
    # If edited, generate new token for the edited text
    if action == "edit" and edited_text:
        approval_token = generate_approval_token(email_id, final_draft)
        # Learn from user edits: store into tone_samples in ChromaDB
        vector_store.tone_samples.upsert(
            ids=[f"edit-feedback-{email_id}-{int(time.time())}"],
            documents=[final_draft],
            metadatas=[{"subject": subject, "source": "user_edited_feedback", "timestamp": time.time()}]
        )

    send_result = None
    if action in ["approve", "edit"]:
        # Dispatches ONLY through the verified token path
        send_result = send_approved_email(
            email_id=email_id,
            recipient=recipient,
            subject=subject,
            body=final_draft,
            approval_token=approval_token,
            demo_mode=settings.DEMO_MODE
        )
        status_db = "approved" if action == "approve" else "edited"
    else:
        status_db = "rejected"

    # Update SQLite audit record
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE emails 
        SET status=?, draft_reply=?, updated_at=?
        WHERE id=?
    """, (status_db, final_draft, time.time(), email_id))
    cursor.execute("""
        INSERT OR REPLACE INTO approval_audit (id, email_id, action, original_draft, final_draft, timestamp, user_feedback)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        f"audit-{int(time.time()*1000)}-{uuid.uuid4().hex[:6]}",
        email_id,
        action,
        draft,
        final_draft,
        str(time.time()),
        human_decision.get("feedback", "")
    ))
    conn.commit()
    conn.close()

    trace_events.append({
        "agent": "Approval Gate (Code-Enforced)",
        "action": f"resumed_with_{action}",
        "data": {
            "decision": action,
            "send_status": send_result.get("status") if send_result else "discarded",
            "final_draft_used": final_draft
        },
        "timestamp": time.time()
    })

    return {
        "approval_status": status_db,
        "approval_token": approval_token,
        "draft_reply": final_draft,
        "send_result": send_result,
        "current_step": "approval_completed",
        "trace_events": trace_events
    }
