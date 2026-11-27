import os
import re

SIDEPANEL_HTML_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../extension/sidepanel.html"))
SIDEPANEL_JS_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../extension/sidepanel.js"))

def test_sidepanel_files_exist():
    assert os.path.exists(SIDEPANEL_HTML_PATH), "sidepanel.html missing"
    assert os.path.exists(SIDEPANEL_JS_PATH), "sidepanel.js missing"
    
    with open(SIDEPANEL_HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()
    
    assert "sidepanel.js" in html, "sidepanel.html must link to sidepanel.js"
    assert "timeline-container" in html, "Timeline container missing"
    assert "approval-draft-input" in html, "Approval draft textarea missing"
    assert "approve-send-btn" in html, "Approve & Send button missing"
    print("✓ Sidepanel HTML structure verified.")

def test_sidepanel_sse_and_approval_contracts():
    with open(SIDEPANEL_JS_PATH, "r", encoding="utf-8") as f:
        js = f.read()

    # 1. Event types handled
    required_events = [
        "plan",
        "rag_retry",
        "tool_call",
        "conflict_replan",
        "critic_score",
        "approval_required"
    ]
    for ev in required_events:
        assert f'event === "{ev}"' in js or f"event === '{ev}'" in js, f"Missing SSE event handler for: {ev}"

    # 2. Approval flow & draft insertion
    assert "/api/approve" in js, "Must call /api/approve endpoint on user decision"
    assert "INSERT_APPROVED_DRAFT" in js, "Must broadcast approved draft to content script"

    # 3. Security checks: Zero direct sends, zero LLM keys
    assert "gmail.users.messages.send" not in js, "Direct Gmail Send SDK method found!"
    assert "AIzaSy" not in js, "Hardcoded Google API key found!"
    assert "gsk_" not in js, "Hardcoded Groq API key found!"
    assert "eval(" not in js, "Insecure eval() found!"

    print("✓ Sidepanel SSE contracts and security guardrails verified.")

if __name__ == "__main__":
    print("=== Running Phase 7 Side Panel UI Tests ===")
    test_sidepanel_files_exist()
    test_sidepanel_sse_and_approval_contracts()
    print("\n✅ ALL PHASE 7 TESTS PASSED SUCCESSFULLY!")
