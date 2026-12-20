"""Simple authorization helpers for critical commands."""

from __future__ import annotations

from .config import AUTH_PHRASE, REQUIRE_AUTH


class SecurityManager:
    """Provides confirmation and optional spoken passphrase authorization."""

    def __init__(self, require_auth: bool = REQUIRE_AUTH) -> None:
        self.require_auth = require_auth
        self.authorized = not require_auth

    def authenticate_text(self, text: str) -> bool:
        if text.lower().strip() == AUTH_PHRASE.lower().strip():
            self.authorized = True
            return True
        # Only the actual phrase should be reported as an authentication event.
        # Authorization state is checked separately before critical actions.
        return False

    def is_authorized(self) -> bool:
        return self.authorized

    def confirmation_required_message(self, action: str) -> str:
        if self.require_auth and not self.authorized:
            return f"Please say the authorization phrase before I {action}."
        return f"Please confirm: should I {action}?"
