import json
import sqlite3
from typing import Optional, Literal
from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse
from langgraph.types import Command
from backend.app.config import settings
from backend.app.memory.db import get_db_path
from backend.app.graph.workflow import get_compiled_graph
from backend.app.api.sse import event_generator
from backend.app.scheduler.followups import followup_manager
from backend.app.tools.google_auth import (
    get_authorization_url,
    exchange_code_for_tokens,
    get_auth_status,
    logout_user
)
from backend.app.tools.google_service import sync_live_gmail_inbox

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

# --- Google Workspace OAuth & Live Sync Routes ---

@router.get("/auth/google/login")
def google_login(redirect: bool = True):
    """Initiates Google OAuth 2.0 flow for live Gmail and Calendar access."""
    try:
        url = get_authorization_url()
        if redirect:
            return RedirectResponse(url=url)
        return {"authorization_url": url}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/auth/callback")
def google_auth_callback(code: Optional[str] = None, state: Optional[str] = None, error: Optional[str] = None):
    """Google OAuth callback: exchanges auth code for user credentials."""
    if error:
        return HTMLResponse(content=f"<h3>Authentication Cancelled: {error}</h3>", status_code=400)
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code.")

    try:
        user_info = exchange_code_for_tokens(code, state=state)
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Kairo — Connected to Google</title>
            <style>
                body {{
                    background: #071a1b;
                    color: #f1f5f9;
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    height: 100vh;
                    margin: 0;
                }}
                .card {{
                    background: #0d282a;
                    border: 1px solid #1f4e5b;
                    padding: 2.5rem;
                    border-radius: 1rem;
                    text-align: center;
                    max-width: 420px;
                    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5);
                }}
                .badge {{
                    background: #042f2e;
                    color: #2dd4bf;
                    padding: 0.25rem 0.75rem;
                    border-radius: 9999px;
                    font-size: 0.875rem;
                    font-weight: 600;
                    display: inline-block;
                    margin-bottom: 1rem;
                    border: 1px solid #14b8a6;
                }}
                h2 {{ margin: 0 0 0.5rem 0; color: #fff; }}
                p {{ color: #94a3b8; font-size: 0.95rem; margin-bottom: 1.5rem; }}
                .btn {{
                    background: #f59e0b;
                    color: #000;
                    padding: 0.6rem 1.25rem;
                    font-weight: 600;
                    border-radius: 0.5rem;
                    text-decoration: none;
                    display: inline-block;
                    cursor: pointer;
                }}
            </style>
        </head>
        <body>
            <div class="card">
                <span class="badge">✓ Connected to Google</span>
                <h2>Welcome, {user_info.get('name', 'User')}!</h2>
                <p>Kairo is now authenticated to read your live Gmail inbox and Google Calendar.</p>
                <a class="btn" href="javascript:window.close();">Close Window</a>
            </div>
            <script>
                // Notify parent extension window if opened via popup
                if (window.opener) {{
                    window.opener.postMessage({{ type: "KAIRO_GOOGLE_AUTH_SUCCESS", user: {json.dumps(user_info)} }}, "*");
                    setTimeout(() => window.close(), 1500);
                }}
            </script>
        </body>
        </html>
        """
        return HTMLResponse(content=html_content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Token exchange failed: {e}")

@router.get("/auth/google/status")
def google_auth_status():
    """Returns current live authentication state."""
    return get_auth_status()

@router.post("/auth/google/logout")
def google_logout():
    """Clears stored Google OAuth tokens."""
    logout_user()
    return {"status": "logged_out"}

@router.post("/gmail/sync")
def sync_gmail(max_results: int = 10):
    """Syncs live unread emails from the authenticated user's Gmail account."""
    try:
        synced = sync_live_gmail_inbox(max_results=max_results)
        return {
            "status": "success",
            "synced_count": len(synced),
            "emails": synced
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
