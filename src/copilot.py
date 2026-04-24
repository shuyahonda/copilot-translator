"""M365 Copilot Chat API client via Microsoft Graph."""

import time
from typing import Optional

import requests

from .auth import AuthManager

GRAPH_BASE = "https://graph.microsoft.com/beta"
POLL_INTERVAL = 1.5   # seconds between polls
POLL_TIMEOUT = 60     # max seconds to wait for a response


class CopilotClient:
    def __init__(self, auth: AuthManager):
        self._auth = auth
        self._chat_id: Optional[str] = None

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._auth.get_token()}",
            "Content-Type": "application/json",
        }

    def _ensure_chat(self) -> str:
        """Create a Copilot chat session if one doesn't exist yet."""
        if self._chat_id:
            return self._chat_id

        resp = requests.post(
            f"{GRAPH_BASE}/copilot/chats",
            headers=self._headers(),
            json={},
            timeout=30,
        )
        resp.raise_for_status()
        self._chat_id = resp.json()["id"]
        return self._chat_id

    def _send_message(self, chat_id: str, content: str) -> int:
        """Send a user message and return the current message count before sending."""
        messages_before = self._get_messages(chat_id)
        count_before = len(messages_before)

        resp = requests.post(
            f"{GRAPH_BASE}/copilot/chats/{chat_id}/messages",
            headers=self._headers(),
            json={"body": {"content": content, "contentType": "text"}},
            timeout=30,
        )
        resp.raise_for_status()
        return count_before

    def _get_messages(self, chat_id: str) -> list:
        resp = requests.get(
            f"{GRAPH_BASE}/copilot/chats/{chat_id}/messages",
            headers=self._headers(),
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json().get("value", [])

    def _poll_response(self, chat_id: str, count_before: int) -> str:
        """Poll until a new AI message appears after our user message."""
        deadline = time.monotonic() + POLL_TIMEOUT

        while time.monotonic() < deadline:
            time.sleep(POLL_INTERVAL)
            messages = self._get_messages(chat_id)

            # Look for a new assistant message beyond what existed before
            if len(messages) > count_before + 1:
                for msg in reversed(messages):
                    from_info = msg.get("from", {})
                    # Copilot messages have no user identity (from.user is None or absent)
                    if not from_info.get("user"):
                        body = msg.get("body", {}).get("content", "")
                        if body:
                            return body

        raise TimeoutError("Copilot did not respond within the timeout period.")

    def translate(self, text: str, target_language: str) -> str:
        prompt = (
            f"Translate the following text to {target_language}. "
            "Return only the translated text, no explanations.\n\n"
            f"{text}"
        )

        chat_id = self._ensure_chat()
        count_before = self._send_message(chat_id, prompt)
        return self._poll_response(chat_id, count_before)
