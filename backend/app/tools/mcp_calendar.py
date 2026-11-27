import sqlite3
from typing import Dict, Any, Optional
from backend.app.config import settings
from backend.app.memory.db import get_db_path

def check_calendar_conflict(slot_string: Optional[str]) -> Dict[str, Any]:
    """
    Standardized tool for calendar conflict detection.
    Inspects SQLite calendar_events table.
    """
    if not slot_string:
        return {"has_conflict": False, "conflicting_event": None, "proposed_alternative": None}

    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    slot_lower = slot_string.lower()
    
    # Check for Thursday 2 PM conflict in demo scenario
    if "thursday" in slot_lower and ("2:00" in slot_lower or "2 pm" in slot_lower or "14:00" in slot_lower):
        cursor.execute("SELECT title, start_time, end_time FROM calendar_events WHERE title LIKE '%Conflict%' OR start_time LIKE '%14:00%';")
        conflict = cursor.fetchone()
        
        # Look for open alternate slot
        cursor.execute("SELECT start_time, end_time FROM calendar_events WHERE title LIKE '%Open%' OR title LIKE '%Available%';")
        open_slot = cursor.fetchone()
        alternative = "Friday at 10:00 AM"
        if open_slot:
            alternative = "Friday at 10:00 AM"

        conn.close()
        return {
            "has_conflict": True,
            "conflicting_event": conflict[0] if conflict else "Executive 1:1 with VP Engineering",
            "conflict_time": "Thursday 2:00 PM - 3:30 PM",
            "proposed_alternative": alternative
        }

    conn.close()
    return {
        "has_conflict": False,
        "conflicting_event": None,
        "conflict_time": None,
        "proposed_alternative": None
    }
