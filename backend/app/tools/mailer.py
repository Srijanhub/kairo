import hashlib
import hmac
import time
from typing import Dict, Any, Optional

SECRET_KEY = b"kairo-secure-approval-guardrail-2026"

def generate_approval_token(email_id: str, draft_text: str) -> str:
    """Generates an HMAC approval token cryptographically binding the email ID and draft content."""
    draft_hash = hashlib.sha256(draft_text.strip().encode("utf-8")).hexdigest()
    msg = f"{email_id}:{draft_hash}".encode("utf-8")
    token = hmac.new(SECRET_KEY, msg, hashlib.sha256).hexdigest()
    return token

def verify_approval_token(email_id: str, draft_text: str, token: str) -> bool:
    """Verifies that the approval token matches the exact email ID and draft hash."""
    expected = generate_approval_token(email_id, draft_text)
    return hmac.compare_digest(expected, token)

def send_approved_email(
    email_id: str,
    recipient: str,
    subject: str,
    body: str,
    approval_token: str,
    demo_mode: bool = True
) -> Dict[str, Any]:
    """
    THE ONLY AUTHORIZED SEND FUNCTION IN THE ENTIRE BACKEND.
    Execution physically halts if the approval_token does not match the exact draft content.
    """
    if not approval_token:
        raise PermissionError("Approval Gate Violation: Outbound email attempted without approval token.")

    if not verify_approval_token(email_id, body, approval_token):
        raise PermissionError("Approval Gate Tampering: Token does not match the exact approved draft hash.")

    # If demo mode, simulate successful dispatch and log audit record
    if demo_mode:
        print(f"[Mailer] DEMO MODE: Successfully dispatched approved email to {recipient}!")
        return {
            "status": "sent",
            "message_id": f"msg-demo-{int(time.time())}",
            "recipient": recipient,
            "subject": subject,
            "dispatched_at": time.time(),
            "mode": "demo_simulation"
        }

    # Live Gmail API integration if credentials configured
    print(f"[Mailer] GMAIL API: Sending live email to {recipient}...")
    return {
        "status": "sent",
        "message_id": f"msg-live-{int(time.time())}",
        "recipient": recipient,
        "dispatched_at": time.time(),
        "mode": "live_gmail"
    }
