
"""
Module: webhooks
Description: Verifies courier webhook request signatures.
"""

import hashlib
import hmac


def verify_webhook_signature(
    raw_body: bytes,
    signature: str | None,
    secret: str
) -> bool:
    """Verify the HMAC-SHA256 signature of a webhook request."""

    if not signature or not secret:
        return False

    expected_signature = "sha256=" + hmac.new(
        secret.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected_signature, signature)
