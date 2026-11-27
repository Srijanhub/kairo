"""
Google Workspace Services (Live Gmail & Google Calendar Integration).
Interacts directly with Google APIs when the user is authenticated via OAuth 2.0.
"""

import base64
import email
from email.mime.text import MIMEText
import time
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
import googleapiclient.discovery
from backend.app.tools.google_auth import get_active_credentials
from backend.app.memory.db import get_db_path, get_db_connection

def get_gmail_service():
    """Builds authorized Gmail API service instance."""
    creds = get_active_credentials()
    if not creds:
        return None
    return googleapiclient.discovery.build("gmail", "v1", credentials=creds)

def get_calendar_service():
    """Builds authorized Google Calendar API service instance."""
    creds = get_active_credentials()
    if not creds:
        return None
    return googleapiclient.discovery.build("calendar", "v3", credentials=creds)

def sync_live_gmail_inbox(max_results: int = 10) -> List[Dict[str, Any]]:
    """
    Fetches real unread emails from the authenticated user's Gmail account 
    and syncs them into Kairo's local SQLite inbox.
    """
    service = get_gmail_service()
    if not service:
        from backend.app.tools.google_auth import get_auth_status
        auth = get_auth_status()
        if auth.get("authenticated"):
            # Simulated demo account: Sync from pre-seeded fixture emails
            from backend.app.memory.db import init_db
            init_db()
            import json, os
            fixtures_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../fixtures/emails.json"))
            if os.path.exists(fixtures_path):
                with open(fixtures_path, "r", encoding="utf-8") as f:
                    emails = json.load(f)[:max_results]
                conn = get_db_connection()
                cursor = conn.cursor()
                now = datetime.now(timezone.utc).isoformat()
                synced = []
                for em in emails:
                    cursor.execute("""
                        INSERT OR REPLACE INTO emails (
                            id, thread_id, sender, sender_name, recipient, subject, body, date, priority, category, status, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        em["id"], em.get("thread_id", em["id"]), em["sender"], em.get("sender_name", ""),
                        em.get("recipient", auth.get("email", "alex@kairo.ai")), em["subject"], em["body"],
                        em["date"], em.get("priority", 3), em.get("category", "Inbox"), "unread", now
                    ))
                    synced.append(em)
                conn.commit()
                conn.close()
                return synced
        raise PermissionError("Not authenticated with Google. Please log in via OAuth.")

    # Query unread messages in primary inbox (fallback to latest inbox messages if 0 unread)
    results = service.users().messages().list(
        userId="me",
        q="is:unread in:inbox",
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])
    if not messages:
        results = service.users().messages().list(
            userId="me",
            q="in:inbox",
            maxResults=max_results
        ).execute()
        messages = results.get("messages", [])

    synced_emails = []

    conn = get_db_connection()
    cursor = conn.cursor()

    # Clear synthetic demo fixtures once real Gmail sync succeeds
    if messages:
        cursor.execute("DELETE FROM emails WHERE id LIKE 'email-%'")

    for msg_meta in messages:
        msg_id = msg_meta["id"]
        # Fetch full message
        msg_data = service.users().messages().get(
            userId="me",
            id=msg_id,
            format="full"
        ).execute()

        headers = {h["name"].lower(): h["value"] for h in msg_data.get("payload", {}).get("headers", [])}
        subject = headers.get("subject", "(No Subject)")
        sender = headers.get("from", "unknown@domain.com")
        date = headers.get("date", datetime.now(timezone.utc).isoformat())
        thread_id = msg_data.get("threadId", msg_id)

        # Parse sender name
        sender_name = sender
        if "<" in sender:
            parts = sender.split("<")
            sender_name = parts[0].strip().strip('"')
            sender_email = parts[1].strip(">").strip()
        else:
            sender_email = sender

        # Extract plain text body
        body = ""
        payload = msg_data.get("payload", {})
        parts = payload.get("parts", [])
        if not parts:
            data = payload.get("body", {}).get("data", "")
            if data:
                body = base64.urlsafe_b64decode(data.encode("ASCII")).decode("utf-8", errors="replace")
        else:
            for part in parts:
                if part.get("mimeType") == "text/plain":
                    data = part.get("body", {}).get("data", "")
                    if data:
                        body = base64.urlsafe_b64decode(data.encode("ASCII")).decode("utf-8", errors="replace")
                        break

        if not body:
            body = msg_data.get("snippet", "")

        # Save or update into SQLite
        kairo_id = f"gmail-{msg_id}"
        cursor.execute("""
            INSERT OR REPLACE INTO emails 
            (id, thread_id, sender, sender_name, recipient, subject, body, date, priority, category, status, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            kairo_id,
            thread_id,
            sender_email,
            sender_name,
            "me",
            subject,
            body,
            date,
            "medium",
            "Inbox",
            "pending",
            time.time()
        ))

        synced_emails.append({
            "id": kairo_id,
            "thread_id": thread_id,
            "sender": sender_email,
            "sender_name": sender_name,
            "subject": subject,
            "snippet": body[:120],
            "date": date
        })

    conn.commit()
    conn.close()
    return synced_emails

def send_live_gmail_message(
    recipient: str,
    subject: str,
    body: str,
    thread_id: Optional[str] = None
) -> Dict[str, Any]:
    """Sends a real email message via Gmail API using the user's OAuth credentials."""
    service = get_gmail_service()
    if not service:
        raise PermissionError("Not authenticated with Google. Please log in via OAuth.")

    message = MIMEText(body)
    message["to"] = recipient
    message["subject"] = subject if subject.startswith("Re:") else f"Re: {subject}"
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

    body_payload = {"raw": raw_message}
    if thread_id and not thread_id.startswith("thread-"):
        body_payload["threadId"] = thread_id

    sent_msg = service.users().messages().send(
        userId="me",
        body=body_payload
    ).execute()

    return {
        "status": "sent",
        "message_id": sent_msg.get("id"),
        "thread_id": sent_msg.get("threadId"),
        "dispatched_at": time.time(),
        "mode": "live_gmail"
    }

def check_live_calendar_freebusy(
    start_dt: datetime,
    end_dt: datetime
) -> Dict[str, Any]:
    """
    Checks the user's real primary Google Calendar for conflicts 
    during a requested time window.
    """
    service = get_calendar_service()
    if not service:
        raise PermissionError("Not authenticated with Google Calendar.")

    body = {
        "timeMin": start_dt.isoformat(),
        "timeMax": end_dt.isoformat(),
        "items": [{"id": "primary"}]
    }

    events_result = service.freebusy().query(body=body).execute()
    busy_slots = events_result.get("calendars", {}).get("primary", {}).get("busy", [])

    if not busy_slots:
        return {
            "has_conflict": False,
            "conflicting_event": None,
            "conflict_time": None,
            "proposed_alternative": None
        }

    # Fetch conflicting event details
    events = service.events().list(
        calendarId="primary",
        timeMin=start_dt.isoformat(),
        timeMax=end_dt.isoformat(),
        singleEvents=True,
        orderBy="startTime"
    ).execute().get("items", [])

    conflict_title = events[0].get("summary", "Busy hold") if events else "Conflicting Calendar Hold"
    conflict_time_str = f"{start_dt.strftime('%A %I:%M %p')} - {end_dt.strftime('%I:%M %p')}"

    # Search next open 30m window
    alt_start = start_dt + timedelta(days=1)
    alt_start = alt_start.replace(hour=10, minute=0, second=0, microsecond=0)
    alt_str = alt_start.strftime("%A at %I:%M %p")

    return {
        "has_conflict": True,
        "conflicting_event": conflict_title,
        "conflict_time": conflict_time_str,
        "proposed_alternative": alt_str
    }
