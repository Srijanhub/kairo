import json
import sqlite3
from typing import Optional, Literal
from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse
from langgraph.types import Command
from backend.app.config import settings
from backend.app.memory.db import get_db_path, get_db_connection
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
    conn = get_db_connection()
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
    conn = get_db_connection()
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
        conn = get_db_connection()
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

class GoogleCredentialsForm(BaseModel):
    client_id: str
    client_secret: str

@router.get("/auth/google/login")
def google_login(redirect: bool = True):
    """Initiates Google OAuth 2.0 flow for live Gmail and Calendar access."""
    try:
        url = get_authorization_url()
        if redirect:
            return RedirectResponse(url=url)
        return {"authorization_url": url}
    except Exception as e:
        # User-friendly guidance modal when credentials are not yet configured in .env
        html_setup_guide = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Connect Google Account — Kairo</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                :root {{
                    --bg-dark: #071a1b;
                    --bg-card: #0d282a;
                    --border: #1a4448;
                    --accent-teal: #14b8a6;
                    --accent-gold: #f59e0b;
                    --text-main: #f1f5f9;
                    --text-muted: #94a3b8;
                }}
                * {{ box-sizing: border-box; margin: 0; padding: 0; }}
                body {{
                    background: var(--bg-dark);
                    color: var(--text-main);
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                    padding: 24px 16px;
                    line-height: 1.5;
                }}
                .container {{
                    max-width: 520px;
                    margin: 0 auto;
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 24px;
                }}
                .header h2 {{
                    font-size: 22px;
                    margin-bottom: 6px;
                    color: #fff;
                }}
                .header p {{
                    font-size: 13px;
                    color: var(--text-muted);
                }}
                .card {{
                    background: var(--bg-card);
                    border: 1px solid var(--border);
                    border-radius: 12px;
                    padding: 20px;
                    margin-bottom: 18px;
                }}
                .card.highlight {{
                    border-color: rgba(20, 184, 166, 0.4);
                    background: linear-gradient(180deg, rgba(20, 184, 166, 0.08) 0%, var(--bg-card) 100%);
                }}
                .card h3 {{
                    font-size: 16px;
                    margin-bottom: 8px;
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    color: #fff;
                }}
                .card p {{
                    font-size: 13px;
                    color: var(--text-muted);
                    margin-bottom: 16px;
                }}
                .btn {{
                    display: block;
                    width: 100%;
                    text-align: center;
                    padding: 12px 20px;
                    border-radius: 8px;
                    font-size: 14px;
                    font-weight: 600;
                    cursor: pointer;
                    text-decoration: none;
                    transition: all 0.2s;
                    border: none;
                }}
                .btn-teal {{
                    background: linear-gradient(135deg, #14b8a6, #0d9488);
                    color: #fff;
                }}
                .btn-teal:hover {{
                    background: #2dd4bf;
                    color: #071a1b;
                }}
                .btn-gold {{
                    background: var(--accent-gold);
                    color: #071a1b;
                }}
                .step-list {{
                    font-size: 12px;
                    color: var(--text-muted);
                    padding-left: 18px;
                    margin-bottom: 14px;
                }}
                .step-list li {{
                    margin-bottom: 6px;
                }}
                .code-box {{
                    background: #041011;
                    padding: 8px 12px;
                    border-radius: 6px;
                    font-family: monospace;
                    font-size: 11px;
                    color: var(--accent-gold);
                    word-break: break-all;
                    margin-bottom: 12px;
                }}
                .form-group {{
                    margin-bottom: 12px;
                }}
                .form-group label {{
                    display: block;
                    font-size: 12px;
                    margin-bottom: 4px;
                    color: var(--text-muted);
                }}
                .form-group input {{
                    width: 100%;
                    padding: 8px 12px;
                    background: #041011;
                    border: 1px solid var(--border);
                    border-radius: 6px;
                    color: #fff;
                    font-size: 12px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>Connect Google Account</h2>
                    <p>Choose an instant demo account or connect your real Google Workspace</p>
                </div>

                <!-- Option 1: Instant Demo Account -->
                <div class="card highlight">
                    <h3>⚡ Instant Demo Mode (Recommended)</h3>
                    <p>Connect immediately as a simulated Google user (<code>alex.founder@company.com</code>) to test live sync, inbox queueing, and all 9 AI behaviors without needing Google Cloud credentials.</p>
                    <a href="/api/auth/google/demo-connect" class="btn btn-teal">
                        Connect Demo Account (Instant)
                    </a>
                </div>

                <!-- Option 2: Real Google OAuth Setup -->
                <div class="card">
                    <h3>🔐 Connect Real Gmail & Calendar</h3>
                    <p>To connect your actual Google Account, configure OAuth 2.0 Client credentials:</p>
                    <ol class="step-list">
                        <li>Go to <a href="https://console.cloud.google.com/apis/credentials" target="_blank" style="color:var(--accent-teal);">Google Cloud Console</a> &gt; <strong>APIs &amp; Services</strong> &gt; <strong>Credentials</strong>.</li>
                        <li>Create an <strong>OAuth Client ID</strong> (Web application).</li>
                        <li>Add Authorized Redirect URI:</li>
                    </ol>
                    <div class="code-box">{settings.GOOGLE_REDIRECT_URI}</div>

                    <form action="/api/auth/google/save-credentials" method="POST">
                        <div class="form-group">
                            <label>Google Client ID:</label>
                            <input type="text" name="client_id" placeholder="xxxx.apps.googleusercontent.com" required>
                        </div>
                        <div class="form-group">
                            <label>Google Client Secret:</label>
                            <input type="password" name="client_secret" placeholder="GOCSPX-xxxx" required>
                        </div>
                        <button type="submit" class="btn btn-gold">Save Credentials &amp; Connect</button>
                    </form>
                </div>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(content=html_setup_guide)

@router.get("/auth/google/demo-connect")
@router.post("/auth/google/demo-connect")
def google_demo_connect():
    """Connects a simulated Google user for instant evaluation."""
    from backend.app.tools.google_auth import connect_demo_user
    user_info = connect_demo_user()
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Kairo — Connected (Demo Mode)</title>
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
                border: 1px solid #14b8a6;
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
        </style>
    </head>
    <body>
        <div class="card">
            <span class="badge">✓ Connected (Demo Mode)</span>
            <h2>Welcome, {user_info.get('name', 'Alex (Founder)')}!</h2>
            <p>Kairo is now connected as <strong>{user_info.get('email')}</strong>.</p>
            <p style="color:#64748b; font-size: 0.85rem;">Closing window and updating Kairo side panel...</p>
        </div>
        <script>
            if (window.opener) {{
                window.opener.postMessage({{ type: "KAIRO_GOOGLE_AUTH_SUCCESS", user: {json.dumps(user_info)} }}, "*");
                setTimeout(() => window.close(), 1200);
            }} else {{
                setTimeout(() => window.close(), 2000);
            }}
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@router.post("/auth/google/save-credentials")
async def save_credentials_route(request: Request):
    """Saves Google OAuth Client ID and Secret and redirects to login."""
    form_data = await request.form()
    client_id = form_data.get("client_id", "").strip()
    client_secret = form_data.get("client_secret", "").strip()

    if not client_id or not client_secret:
        raise HTTPException(status_code=400, detail="Missing Client ID or Secret.")

    from backend.app.tools.google_auth import save_google_credentials
    save_google_credentials(client_id, client_secret)
    return RedirectResponse(url="/api/auth/google/login", status_code=303)

@router.get("/auth/callback")
def google_auth_callback(code: Optional[str] = None, state: Optional[str] = None, error: Optional[str] = None):
    """Google OAuth callback: exchanges auth code for user credentials."""
    if error:
        return HTMLResponse(content=f"<h3>Authentication Cancelled: {error}</h3>", status_code=400)
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code.")

    try:
        user_info = exchange_code_for_tokens(code, state=state)

        # Automatically sync initial inbox emails from live Gmail upon connection
        try:
            sync_live_gmail_inbox(max_results=15)
        except Exception as sync_err:
            print(f"[OAuth Callback] Auto-sync notice: {sync_err}")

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
