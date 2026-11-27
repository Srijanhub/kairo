import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import json
import sqlite3
from datetime import datetime
from backend.app.config import settings
from backend.app.memory.db import init_db, get_db_path
from backend.app.memory.vector_store import vector_store

FIXTURES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../fixtures"))

def load_json(filename: str):
    path = os.path.join(FIXTURES_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def run_ingestion():
    print("=== Step 1: Initializing SQLite Database ===")
    init_db()
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Load fixtures
    emails = load_json("emails.json")
    sent_history = load_json("sent_history.json")
    calendar_events = load_json("calendar_events.json")
    docs = load_json("docs.json")

    print(f"=== Step 2: Ingesting {len(emails)} Emails into SQLite ===")
    now = datetime.utcnow().isoformat()
    for email in emails:
        cursor.execute("""
            INSERT OR REPLACE INTO emails (
                id, thread_id, sender, sender_name, recipient, subject, body, date, priority, category, status, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            email["id"],
            email.get("thread_id", email["id"]),
            email["sender"],
            email.get("sender_name", ""),
            email.get("recipient", "alex@kairo.ai"),
            email["subject"],
            email["body"],
            email["date"],
            email.get("priority", 3),
            email.get("category", "Unclassified"),
            email.get("status", "unread"),
            now
        ))

    print(f"=== Step 3: Ingesting {len(calendar_events)} Calendar Events into SQLite ===")
    for event in calendar_events:
        cursor.execute("""
            INSERT OR REPLACE INTO calendar_events (
                id, title, start_time, end_time, attendees, location
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            event["id"],
            event["title"],
            event["start_time"],
            event["end_time"],
            event.get("attendees", ""),
            event.get("location", "")
        ))

    print("=== Step 4: Seeding Core VIP Contacts into SQLite ===")
    contacts = [
        ("s.jenkins@vanguard-ventures.com", "Sarah Jenkins", "Board Member & Managing Partner", "VIP", "Direct, concise, 2-3 sentences. Wants metrics upfront.", "Key investor from Vanguard Ventures."),
        ("david.chen@kairo.ai", "David Chen", "CEO & Co-founder", "VIP", "Action-oriented, bullet points for approvals.", "Internal co-founder."),
        ("rachel.adams@enterprise-client.com", "Rachel Adams", "VP Procurement", "Client", "Formal, legally precise.", "Key decision maker for $120k contract renewal.")
    ]
    for c in contacts:
        cursor.execute("""
            INSERT OR REPLACE INTO contacts (
                email, name, role, relationship, tone_preference, notes
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, c)

    conn.commit()
    conn.close()
    print("✓ SQLite ingestion complete.")

    print("=== Step 5: Ingesting ChromaDB Collections ===")
    # 1. Knowledge Docs
    print(f"Ingesting {len(docs)} documents into ChromaDB 'knowledge_docs'...")
    vector_store.knowledge_docs.upsert(
        ids=[d["id"] for d in docs],
        documents=[d["content"] for d in docs],
        metadatas=[{"title": d["title"], "category": d["category"]} for d in docs]
    )

    # 2. Tone Samples
    print(f"Ingesting {len(sent_history)} sent emails into ChromaDB 'tone_samples'...")
    vector_store.tone_samples.upsert(
        ids=[s["id"] for s in sent_history],
        documents=[s["body"] for s in sent_history],
        metadatas=[{"subject": s["subject"], "recipient": s["recipient"], "date": s["date"]} for s in sent_history]
    )

    # 3. Past Threads (Ingest past sent emails and VIP emails into past_threads for context search)
    past_thread_docs = [s["body"] for s in sent_history] + [emails[0]["body"]]
    past_thread_ids = [f"past-{s['id']}" for s in sent_history] + ["past-thread-001"]
    past_thread_metas = [{"subject": s["subject"], "type": "sent_thread"} for s in sent_history] + [{"subject": emails[0]["subject"], "type": "demo_thread"}]
    
    print(f"Ingesting {len(past_thread_docs)} items into ChromaDB 'past_threads'...")
    vector_store.past_threads.upsert(
        ids=past_thread_ids,
        documents=past_thread_docs,
        metadatas=past_thread_metas
    )

    print("✓ ChromaDB ingestion complete.")
    print("=== All Phase 1 Storage & Fixtures Successfully Initialized! ===")

if __name__ == "__main__":
    run_ingestion()
