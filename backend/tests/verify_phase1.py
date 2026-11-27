import os
import sqlite3
from backend.app.config import settings
from backend.app.memory.vector_store import vector_store

def verify():
    print("=== Testing Phase 1: Data & Storage Ingestion ===")
    
    # 1. Test SQLite
    db_path = settings.SQLITE_DB_PATH
    assert os.path.exists(db_path), f"SQLite DB not found at {db_path}"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM emails;")
    email_count = cursor.fetchone()[0]
    print(f"✓ SQLite emails count: {email_count} (Expected: 40)")
    assert email_count == 40, f"Expected 40 emails, got {email_count}"

    cursor.execute("SELECT id, subject, sender FROM emails WHERE id='email-001';")
    demo_email = cursor.fetchone()
    print(f"✓ Demo scenario email verified: {demo_email[0]} - '{demo_email[1]}' from {demo_email[2]}")
    assert "Board Review reschedule" in demo_email[1]

    cursor.execute("SELECT COUNT(*) FROM calendar_events;")
    cal_count = cursor.fetchone()[0]
    print(f"✓ SQLite calendar events count: {cal_count}")

    cursor.execute("SELECT title, start_time FROM calendar_events WHERE title LIKE '%Conflict%';")
    conflict_event = cursor.fetchone()
    print(f"✓ Verified deliberate conflict: '{conflict_event[0]}' at {conflict_event[1]}")

    conn.close()

    # 2. Test ChromaDB Knowledge Query
    print("\n=== Testing ChromaDB Vector Store Queries ===")
    knowledge_results = vector_store.search_knowledge("Q4 Board Review net retention", n_results=2)
    print(f"✓ Found {len(knowledge_results)} knowledge docs matching 'Q4 Board Review net retention':")
    for r in knowledge_results:
        print(f"   - [Sim: {r['similarity']:.2f}] {r['metadata'].get('title')}")
    assert len(knowledge_results) > 0

    # 3. Test ChromaDB Tone Samples Query
    tone_results = vector_store.get_tone_samples("executive meeting scheduling reply", n_results=2)
    print(f"✓ Found {len(tone_results)} tone samples matching 'executive meeting scheduling reply':")
    for t in tone_results:
        print(f"   - [Sim: {t['similarity']:.2f}] Subject: {t['metadata'].get('subject')}")
    assert len(tone_results) > 0

    print("\n✅ PHASE 1 VERIFICATION PASSED COMPLETELY!")

if __name__ == "__main__":
    verify()
