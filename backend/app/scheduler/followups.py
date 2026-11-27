import time
import sqlite3
from typing import List, Dict, Any
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from backend.app.config import settings
from backend.app.memory.db import get_db_path, get_db_connection

class FollowUpManager:
    """Monitors open obligations and flags overdue action items (Behavior #8)."""

    def __init__(self):
        self.scheduler = BackgroundScheduler(daemon=True)
        self.active_alerts: List[Dict[str, Any]] = []

    def start(self):
        if not self.scheduler.running:
            self.scheduler.add_job(
                self.check_overdue_obligations,
                'interval',
                minutes=5,
                id='overdue_checker'
            )
            self.scheduler.start()
            print("[FollowUpManager] APScheduler background worker started.")

    def stop(self):
        if self.scheduler.running:
            self.scheduler.shutdown()

    def get_tracked_followups(self) -> List[Dict[str, Any]]:
        """Queries SQLite tasks joined with emails to compute urgency and overdue state."""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT t.id, t.email_id, t.description, t.assignee, t.due_date, t.status, 
                   e.subject, e.sender, e.sender_name, e.date
            FROM tasks t
            LEFT JOIN emails e ON t.email_id = e.id
            ORDER BY t.created_at DESC
        """)
        rows = cursor.fetchall()
        conn.close()

        now = datetime.now(timezone.utc)
        followups = []
        for r in rows:
            task_id, email_id, desc, assignee, due_date, status, subject, sender, sender_name, email_date = r
            
            is_overdue = False
            days_open = 1
            if due_date:
                try:
                    due_dt = datetime.fromisoformat(due_date.replace("Z", "+00:00"))
                    if now > due_dt and status != "completed":
                        is_overdue = True
                except Exception:
                    pass

            followups.append({
                "task_id": task_id,
                "email_id": email_id,
                "description": desc,
                "assignee": assignee,
                "due_date": due_date,
                "status": status,
                "is_overdue": is_overdue,
                "email_subject": subject or "General Task",
                "sender": sender_name or sender or "Internal"
            })
        return followups

    def check_overdue_obligations(self):
        """Scans for overdue tasks and stages alert notifications."""
        items = self.get_tracked_followups()
        overdue = [i for i in items if i["is_overdue"]]
        self.active_alerts = overdue
        if overdue:
            print(f"[FollowUpManager] Detected {len(overdue)} overdue action items needing attention.")

followup_manager = FollowUpManager()
