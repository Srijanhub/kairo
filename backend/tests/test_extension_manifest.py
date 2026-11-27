import os
import json
import re

EXTENSION_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../extension"))

def test_manifest_structure():
    manifest_path = os.path.join(EXTENSION_DIR, "manifest.json")
    assert os.path.exists(manifest_path), "manifest.json does not exist"

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    # 1. MV3 checks
    assert manifest.get("manifest_version") == 3, "Must be Manifest V3"
    assert manifest.get("name")
    assert manifest.get("version")

    # 2. Key components exist on disk
    worker = manifest.get("background", {}).get("service_worker")
    assert worker and os.path.exists(os.path.join(EXTENSION_DIR, worker)), f"Service worker missing: {worker}"

    popup = manifest.get("action", {}).get("default_popup")
    assert popup and os.path.exists(os.path.join(EXTENSION_DIR, popup)), f"Popup HTML missing: {popup}"

    options = manifest.get("options_ui", {}).get("page")
    assert options and os.path.exists(os.path.join(EXTENSION_DIR, options)), f"Options HTML missing: {options}"

    sidepanel = manifest.get("side_panel", {}).get("default_path")
    assert sidepanel and os.path.exists(os.path.join(EXTENSION_DIR, sidepanel)), f"Sidepanel HTML missing: {sidepanel}"

    # 3. Icons verification
    icons = manifest.get("icons", {})
    for size in ["16", "32", "48", "128"]:
        assert size in icons, f"Missing icon size {size}"
        assert os.path.exists(os.path.join(EXTENSION_DIR, icons[size])), f"Icon {icons[size]} does not exist"

    print("✓ Manifest V3 structure and component paths verified.")

def test_security_and_lint_audits():
    """
    Acceptance Criteria:
    - Test/lint: the extension source contains NO direct Gmail send call and NO LLM API keys.
    - Strict CSP: NO eval() or remote scripts.
    """
    forbidden_patterns = [
        (r"\bhttps://gmail\.googleapis\.com/upload/gmail/v1/users/[^/]+/messages/send\b", "Direct Gmail Send REST URL"),
        (r"\bgmail\.users\.messages\.send\b", "Direct Gmail Send SDK method"),
        (r"\beval\(", "Insecure eval() call"),
        (r"\bnew\s+Function\(", "Insecure Function() constructor"),
        (r"AIzaSy[A-Za-z0-9_-]{33}", "Hardcoded Google API Key"),
        (r"gsk_[A-Za-z0-9]{40,}", "Hardcoded Groq API Key")
    ]

    for root, _, files in os.walk(EXTENSION_DIR):
        for file in files:
            if file.endswith((".js", ".ts", ".html", ".json")) and not file.endswith(".png"):
                file_path = os.path.join(root, file)
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                for pattern, desc in forbidden_patterns:
                    match = re.search(pattern, content)
                    assert match is None, f"Security Violation: Found {desc} in {file_path}"

    print("✓ Security lint audit passed: Zero LLM keys, zero direct Gmail sends, zero eval calls.")

if __name__ == "__main__":
    print("=== Running Phase 5 Extension Shell & Security Tests ===")
    test_manifest_structure()
    test_security_and_lint_audits()
    print("\n✅ ALL PHASE 5 TESTS PASSED SUCCESSFULLY!")
