import json
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.tools.mailer import generate_approval_token

client = TestClient(app)

def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["app"] == "Kairo Executive Assistant"
    print("✓ /api/health passed")

def test_list_emails_endpoint():
    res = client.get("/api/emails")
    assert res.status_code == 200
    data = res.json()
    assert data["count"] >= 40
    assert any(e["id"] == "email-001" for e in data["emails"])
    print(f"✓ /api/emails passed ({data['count']} emails found)")

def test_process_stream_sse():
    print("Testing /api/process-stream with email-001...")
    res = client.post("/api/process-stream", json={"email_id": "email-001"})
    assert res.status_code == 200
    assert "text/event-stream" in res.headers["content-type"]
    
    # Read SSE events
    lines = res.text.split("\r\n")
    events = [l for l in lines if l.startswith("event: ")]
    print(f"✓ Received {len(events)} SSE stream events:")
    for ev in events:
        print(f"   {ev}")
    
    assert any("approval_required" in ev for ev in events)
    assert any("plan" in ev for ev in events)
    assert any("critic_score" in ev for ev in events)
    assert any("conflict_replan" in ev for ev in events)
    print("✓ /api/process-stream SSE successfully verified all required agentic events")

def test_approve_endpoint():
    # Test approval
    token = generate_approval_token("email-001", "Approved draft")
    res = client.post("/api/approve", json={
        "email_id": "email-001",
        "action": "approve",
        "approval_token": token
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["decision"] == "approve"
    print("✓ /api/approve passed")

def test_followups_endpoint():
    res = client.get("/api/followups")
    assert res.status_code == 200
    data = res.json()
    assert "followups" in data
    print(f"✓ /api/followups passed ({data['count']} items tracked)")

if __name__ == "__main__":
    print("=== Running Phase 4 API & Streaming Test Suite ===")
    test_health_endpoint()
    test_list_emails_endpoint()
    test_process_stream_sse()
    test_approve_endpoint()
    test_followups_endpoint()
    print("\n✅ ALL PHASE 4 API TESTS PASSED!")
