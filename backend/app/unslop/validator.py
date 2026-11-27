import re
from typing import Tuple, List
from backend.app.unslop.rules import BANNED_PHRASES

class UnslopValidator:
    """Validates and enforces human, executive-grade tone on drafted replies."""

    @staticmethod
    def check_for_banned_phrases(text: str) -> List[str]:
        """Returns any banned AI clichés found in the text."""
        lowered = text.lower()
        found = []
        for phrase in BANNED_PHRASES:
            if phrase in lowered:
                found.append(phrase)
        return found

    @staticmethod
    def count_sentences(text: str) -> int:
        """Counts sentences in the draft body, ignoring greetings and sign-offs."""
        lines = [l.strip() for l in text.strip().split("\n") if l.strip()]
        body_lines = [l for l in lines if not l.startswith("Hi ") and not l.startswith("Dear ") and not l.startswith("Best") and not l.startswith("Thanks")]
        body_text = " ".join(body_lines)
        sentences = [s for s in re.split(r"[.!?]+", body_text) if s.strip()]
        return len(sentences)

    @classmethod
    def validate(cls, text: str) -> Tuple[bool, str]:
        """Validates draft against Unslop criteria. Returns (is_valid, error_reason)."""
        violations = cls.check_for_banned_phrases(text)
        if violations:
            return False, f"Contains banned AI clichés: {', '.join(violations)}"

        sentence_count = cls.count_sentences(text)
        if sentence_count > 5:
            return False, f"Draft is too verbose ({sentence_count} sentences). Must be 2-4 sentences."

        return True, "Valid executive tone"

    @classmethod
    def sanitize(cls, text: str) -> str:
        """Removes common AI greeting clichés if present."""
        cleaned = text
        for phrase in BANNED_PHRASES:
            pattern = re.compile(re.escape(phrase) + r"[,.!]?", re.IGNORECASE)
            cleaned = pattern.sub("", cleaned)
        # Clean up excess spaces
        cleaned = re.sub(r" +", " ", cleaned).strip()
        return cleaned

unslop_validator = UnslopValidator()
