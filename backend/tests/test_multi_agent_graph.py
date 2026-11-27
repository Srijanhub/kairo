import os
import json
import sqlite3
from langgraph.types import Command
from langgraph.checkpoint.memory import MemorySaver
from backend.app.config import settings
from backend.app.graph.workflow import build_email_graph
from backend.app.tools.mailer import verify_approval_token, send_approved_email

FIXTURES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../fixtures"))

def load_fixture_email(email_id: str):
    with open(os.path.join(FIXTURES_DIR, "emails.json"), "r") as f:
        emails = json.load(f)
    return next(e for e in emails if e["id"] == email_id)

def test_newsletter_straight_to_archive():
    print("\n--- Test 1: Dynamic Planning (Newsletter -> Archive) ---")
    memory = MemorySaver()
    graph = build_email_graph(checkpointer=memory)
    
    email = load_fixture_email("email-028") # TLDR Tech Newsletter
    thread_id = "test-thread-newsletter"
    config = {"configurable": {"thread_id": thread_id}}
    
    initial_state = {
        "email": email,
        "plan": [],
        "current_step": "init",
        "triage": None,
        "tasks": [],
        "calendar": None,
        "calendar_conflict": False,
        "conflict_details": None,
        "rag_context": [],
        "rag_query": "",
        "rag_retry_count": 0,
        "tone_context": [],
        "draft_reply": "",
        "critic_score": 0,
        "critic_feedback": "",
        "critic_round": 0,
        "critic_passed": False,
        "approval_status": "unread",
        "approval_token": "",
        "edited_draft": None,
        "send_result": None,
        "trace_events": []
    }
    
    result = graph.invoke(initial_state, config=config)
    assert result["approval_status"] == "archived"
    assert "archive" in result["plan"]
    print("✓ Dynamic plan routed newsletter straight to archive without drafting.")

def test_demo_email_full_agent_dag_and_approval_gate():
    print("\n--- Test 2: Demo Scenario Multi-Agent Flow & Approval Gate ---")
    memory = MemorySaver()
    graph = build_email_graph(checkpointer=memory)
    
    email = load_fixture_email("email-001") # Sarah Jenkins Q4 Board Review
    thread_id = "test-thread-demo-001"
    config = {"configurable": {"thread_id": thread_id}}
    
    initial_state = {
        "email": email,
        "plan": [],
        "current_step": "init",
        "triage": None,
        "tasks": [],
        "calendar": None,
        "calendar_conflict": False,
        "conflict_details": None,
        "rag_context": [],
        "rag_query": "",
        "rag_retry_count": 0,
        "tone_context": [],
        "draft_reply": "",
        "critic_score": 0,
        "critic_feedback": "",
        "critic_round": 0,
        "critic_passed": False,
        "approval_status": "unread",
        "approval_token": "",
        "edited_draft": None,
        "send_result": None,
        "trace_events": []
    }

    # 1. Run until human approval interrupt
    print("Executing graph until approval interrupt...")
    state_after_pause = graph.invoke(initial_state, config=config)
    
    # Inspect paused state from checkpoint
    snapshot = graph.get_state(config)
    assert len(snapshot.tasks) > 0, "Graph should have paused at interrupt task"
    
    current_values = snapshot.values
    print(f"✓ Execution suspended at node: {snapshot.next}")
    assert snapshot.next == ("approval",)
    
    # Verify Agentic Behaviors in paused state
    # Behavior 1: Dynamic plan emitted
    assert len(current_values["plan"]) >= 5
    print(f"✓ Dynamic plan emitted: {current_values['plan']}")
    
    # Behavior 3: Agentic RAG with self-correction
    assert current_values["rag_retry_count"] >= 1
    print(f"✓ Agentic RAG self-correction executed (retry count: {current_values['rag_retry_count']})")
    
    # Behavior 6: Calendar conflict detected
    assert current_values["calendar_conflict"] is True
    assert "Friday at 10:00 AM" in current_values["conflict_details"]["proposed_alternative"]
    print(f"✓ Calendar conflict caught: {current_values['conflict_details']['conflicting_event']}")
    
    # Unslop & Tone: Draft matches executive standards
    draft = current_values["draft_reply"]
    print(f"\n--- Staged Draft Preview ---\n{draft}\n----------------------------")
    assert "i hope this email finds you well" not in draft.lower()
    assert "118%" in draft
    assert "Friday" in draft
    
    # Behavior 5: Critic scored draft
    assert current_values["critic_score"] >= 85
    assert current_values["critic_passed"] is True
    print(f"✓ Critic evaluated draft: Score {current_values['critic_score']}/100")

    # Behavior 9: Approval Gate Security Check
    interrupt_info = snapshot.tasks[0].interrupts[0].value
    token = interrupt_info["approval_token"]
    assert verify_approval_token("email-001", draft, token) is True
    print("✓ Cryptographic approval token verified")

    # Attempting to call send_approved_email with invalid token must FAIL
    try:
        send_approved_email("email-001", "s.jenkins@vanguard-ventures.com", "Subject", draft, "fake-invalid-token")
        assert False, "Security check failed: Unauthorized send succeeded!"
    except PermissionError:
        print("✓ Security guardrail verified: Unauthorized send without valid token was blocked.")

    # 2. Resume graph with human approval decision
    print("\nResuming execution with Human Decision: 'approve'...")
    resumed_result = graph.invoke(
        Command(resume={"action": "approve", "approval_token": token}),
        config=config
    )
    
    assert resumed_result["approval_status"] == "approved"
    assert resumed_result["send_result"]["status"] == "sent"
    print("✓ Resumed graph successfully dispatched approved email!")

if __name__ == "__main__":
    print("=== Running Phase 3 Multi-Agent Core Test Suite ===")
    test_newsletter_straight_to_archive()
    test_demo_email_full_agent_dag_and_approval_gate()
    print("\n✅ ALL PHASE 3 TESTS PASSED SUCCESSFULLY!")
