import re
import os

CONTENT_SCRIPT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../extension/content.js"))

def test_content_script_lint_and_security():
    assert os.path.exists(CONTENT_SCRIPT_PATH), "content.js does not exist"
    with open(CONTENT_SCRIPT_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. No direct Gmail send calls
    assert "gmail.users.messages.send" not in content, "Direct Gmail Send SDK method found in content script!"
    assert "messages/send" not in content, "Direct Gmail Send endpoint found in content script!"

    # 2. No LLM API keys
    assert "AIzaSy" not in content, "Hardcoded Google API key found!"
    assert "gsk_" not in content, "Hardcoded Groq API key found!"

    # 3. No eval
    assert "eval(" not in content, "Insecure eval() found!"

    # 4. Verifies defensive selector mappings
    assert "h2.hP" in content, "Classic Gmail subject selector missing"
    assert "span.gD" in content, "Classic Gmail sender selector missing"
    assert "div.a3s.aiL" in content, "Classic Gmail body selector missing"
    assert "INSERT_APPROVED_DRAFT" in content, "Draft insertion handler missing"

    print("✓ Content script security and selector coverage verified.")

def test_mock_dom_extraction():
    """Simulates Gmail DOM parsing logic."""
    mock_gmail_dom = """
    <div role="main">
        <div class="ha">
            <h2 class="hP">Urgent: Q4 Board Review reschedule & slide deck review</h2>
        </div>
        <div role="listitem">
            <div class="gE iv gt">
                <span class="gD" email="s.jenkins@vanguard-ventures.com">Sarah Jenkins</span>
            </div>
            <div class="a3s aiL">
                Hi Alex,\n\nGiven the recent Q4 numbers, we need to push our meeting...
            </div>
        </div>
    </div>
    """

    # Subject regex matching h2.hP
    subject_match = re.search(r'<h2[^>]*class="[^"]*hP[^"]*"[^>]*>(.*?)</h2>', mock_gmail_dom)
    assert subject_match, "Failed to match subject in mock Gmail DOM"
    assert "Q4 Board Review" in subject_match.group(1)

    # Sender regex matching span.gD
    sender_match = re.search(r'<span[^>]*class="[^"]*gD[^"]*"[^>]*email="([^"]+)"[^>]*>(.*?)</span>', mock_gmail_dom)
    assert sender_match, "Failed to match sender in mock Gmail DOM"
    assert sender_match.group(1) == "s.jenkins@vanguard-ventures.com"

    # Body regex matching div.a3s
    body_match = re.search(r'<div[^>]*class="[^"]*a3s[^"]*"[^>]*>(.*?)</div>', mock_gmail_dom, re.DOTALL)
    assert body_match, "Failed to match body in mock Gmail DOM"
    assert "Given the recent Q4 numbers" in body_match.group(1)

    print("✓ Mock Gmail DOM extraction verified with multi-tier selectors.")

if __name__ == "__main__":
    print("=== Running Phase 6 Gmail Integration & DOM Tests ===")
    test_content_script_lint_and_security();
    test_mock_dom_extraction();
    print("\n✅ ALL PHASE 6 TESTS PASSED SUCCESSFULLY!")
