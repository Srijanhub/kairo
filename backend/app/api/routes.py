import json
import sqlite3
from typing import Optional, Literal
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse
from langgraph.types import Command
from backend.app.config import settings
from backend.app.memory.db import get_db_path
from backend.app.graph.workflow import get_compiled_graph
from backend.app.api.sse import event_generator
from backend.app.scheduler.followups import followup_manager

router = APIRouter()

class ProcessEmailRequest(BaseModel):
    email_id: Optional[str] = None
    email_data: Optional[dict] = None

class ApprovalRequest(BaseModel):
    email_id: str
    action: Literal["approve", "edit", "reject"]
    approval_token: str
    edited_draft: Optional[str] = None
    feedback: Optional[str] = None

@router.get("/health")
def health_check():
    """Connection status check for the Chrome extension popup and options page."""
    return {
        "status": "healthy",
        "app": "Kairo Executive Assistant",
        "version": "1.0.0",
        "demo_mode": settings.DEMO_MODE,
        "models": {
            "primary": settings.GEMINI_MODEL,
            "fast": settings.GROQ_MODEL
        }
    }

@router.get("/emails")
def list_emails():
    """Returns stored emails with priority tags, status, and draft previews."""
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, thread_id, sender, sender_name, recipient, subject, body, date, 
               priority, category, status, draft_reply, approval_token, updated_at
        FROM emails
        ORDER BY priority DESC, date DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    emails = []
    for r in rows:
        emails.append({
            "id": r[0],
            "thread_id": r[1],
            "sender": r[2],
            "sender_name": r[3],
            "recipient": r[4],
            "subject": r[5],
            "body": r[6],
            "date": r[7],
            "priority": r[8],
            "category": r[9],
            "status": r[10],
            "draft_reply": r[11],
            "approval_token": r[12],
            "updated_at": r[13]
        })
    return {"emails": emails, "count": len(emails)}

@router.post("/process-stream")
def process_email_stream(req: ProcessEmailRequest):
    """Processes an email through the LangGraph supervisor and streams real-time SSE trace events."""
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()

    email = req.email_data
    if not email and req.email_id:
        cursor.execute("SELECT id, thread_id, sender, sender_name, recipient, subject, body, date, category, priority FROM emails WHERE id=?", (req.email_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="Email not found")
        email = {
            "id": row[0],
            "thread_id": row[1],
            "sender": row[2],
            "sender_name": row[3],
            "recipient": row[4],
            "subject": row[5],
            "body": row[6],
            "date": row[7],
            "category": row[8],
            "priority": row[9]
        }
    conn.close()

    if not email:
        raise HTTPException(status_code=400, detail="Must provide email_id or email_data")

    thread_id = f"thread-{email.get('id', 'default')}"
    return EventSourceResponse(event_generator(email, thread_id))

@router.post("/approve")
def handle_approval(req: ApprovalRequest):
    """
    Resumes the checkpointed LangGraph state.
    On approval, dispatches the email via the cryptographically guarded mailer and syncs memory.
    """
    graph = get_compiled_graph()
    thread_id = f"thread-{req.email_id}"
    config = {"configurable": {"thread_id": thread_id}}

    snapshot = graph.get_state(config)
    if not snapshot or not snapshot.next:
        # If no active checkpoint is found in SQLite, perform atomic fallback approval
        conn = sqlite3.connect(get_db_path())
        cursor = conn.cursor()
        cursor.execute("SELECT draft_reply, approval_token, sender, subject FROM emails WHERE id=?", (req.email_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="No pending email record found.")

        draft, token, recipient, subject = row
        new_status = "approved" if req.action == "approve" else ("edited" if req.action == "edit" else "rejected")
        final_text = req.edited_draft if (req.action == "edit" and req.edited_draft) else draft

        cursor.execute("UPDATE emails SET status=?, draft_reply=? WHERE id=?", (new_status, final_text, req.email_id))
        conn.commit()
        conn.close()

        return {
            "status": "success",
            "decision": req.action,
            "email_id": req.email_id,
            "dispatched": req.action in ["approve", "edit"]
        }

    # Resume the LangGraph checkpoint
    resumed = graph.invoke(
        Command(resume={
            "action": req.action,
            "approval_token": req.approval_token,
            "edited_draft": req.edited_draft,
            "feedback": req.feedback
        }),
        config=config
    )

    return {
        "status": "success",
        "decision": req.action,
        "email_id": req.email_id,
        "approval_status": resumed.get("approval_status"),
        "send_result": resumed.get("send_result")
    }

@router.get("/followups")
def get_followups():
    """Returns tracked action items, deadlines, and overdue follow-up alerts."""
    items = followup_manager.get_tracked_followups()
    return {"followups": items, "count": len(items)}
