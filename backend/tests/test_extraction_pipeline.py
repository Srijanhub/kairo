import json
import os
from backend.app.pipeline.engine import extraction_engine
from backend.app.pipeline.schemas import EmailAnalysisResult

FIXTURES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../fixtures"))

def load_fixtures():
    with open(os.path.join(FIXTURES_DIR, "emails.json"), "r") as f:
        return json.load(f)

def test_demo_email_extraction():
    emails = load_fixtures()
    demo_email = next(e for e in emails if e["id"] == "email-001")
    
    result = extraction_engine.analyze_email(demo_email)
    assert isinstance(result, EmailAnalysisResult), "Result must be an EmailAnalysisResult"
    
    # 1. Triage assertions
    assert result.triage.urgency == 5, f"Expected urgency 5, got {result.triage.urgency}"
    assert result.triage.priority == "critical"
    assert result.triage.category == "VIP"
    assert result.triage.suggested_action == "full_agent_workflow"
    assert len(result.triage.rationale) > 10
    
    # 2. Calendar assertions
    assert result.calendar.meeting_requested is True
    assert "Thursday" in result.calendar.requested_slot
    assert "2:00 PM" in result.calendar.requested_slot
    
    # 3. Tasks assertions
    assert len(result.tasks) == 2, f"Expected 2 tasks, got {len(result.tasks)}"
    assert any("pitch deck" in t.description.lower() for t in result.tasks)
    assert any("rescheduled Board Review" in t.description or "Thursday at 2:00 PM" in t.description for t in result.tasks)
    
    # 4. Summary assertions
    assert len(result.summary.tldr) > 20
    assert len(result.summary.key_points) >= 2
    assert "Sarah Jenkins" in result.summary.entities_mentioned

    print("✓ Demo Email (email-001) successfully extracted and validated.")

def test_newsletter_extraction():
    emails = load_fixtures()
    newsletter = next(e for e in emails if e["category"] == "Newsletter")
    
    result = extraction_engine.analyze_email(newsletter)
    assert result.triage.category == "Newsletter"
    assert result.triage.urgency == 1
    assert result.triage.suggested_action == "read_and_archive"
    assert len(result.tasks) == 0
    print("✓ Newsletter email successfully identified with zero action items.")

def test_spam_extraction():
    emails = load_fixtures()
    spam = next(e for e in emails if e["category"] == "Spam")
    
    result = extraction_engine.analyze_email(spam)
    assert result.triage.category == "Spam"
    assert result.triage.urgency == 1
    assert result.triage.suggested_action == "ignore"
    assert len(result.tasks) == 0
    print("✓ Spam email successfully routed to ignore.")

def test_multitask_email_extraction():
    emails = load_fixtures()
    multitask = next(e for e in emails if e["id"] == "email-013")
    
    result = extraction_engine.analyze_email(multitask)
    assert result.triage.category == "Action Required"
    assert len(result.tasks) >= 3, f"Expected 3 tasks for lease/payroll email, got {len(result.tasks)}"
    print(f"✓ Multi-request email decomposed into {len(result.tasks)} atomic tasks.")

if __name__ == "__main__":
    print("=== Running Phase 2 Extraction Pipeline Tests ===")
    test_demo_email_extraction()
    test_newsletter_extraction()
    test_spam_extraction()
    test_multitask_email_extraction()
    print("\n✅ ALL PHASE 2 TESTS PASSED!")
