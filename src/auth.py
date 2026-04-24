"""MSAL-based authentication for Microsoft 365."""

import json
import threading
from pathlib import Path

import msal


CACHE_PATH = Path.home() / ".copilot-translator" / "token_cache.json"

SCOPES = [
    "https://graph.microsoft.com/CopilotChat.ReadWrite",
    "https://graph.microsoft.com/User.Read",
]


class AuthManager:
    def __init__(self, client_id: str, tenant_id: str):
        self._lock = threading.Lock()
        self._cache = msal.SerializableTokenCache()

        if CACHE_PATH.exists():
            self._cache.deserialize(CACHE_PATH.read_text(encoding="utf-8"))

        self._app = msal.PublicClientApplication(
            client_id,
            authority=f"https://login.microsoftonline.com/{tenant_id}",
            token_cache=self._cache,
        )

    def _save_cache(self) -> None:
        if self._cache.has_state_changed:
            CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
            CACHE_PATH.write_text(self._cache.serialize(), encoding="utf-8")

    def get_token(self) -> str:
        with self._lock:
            accounts = self._app.get_accounts()
            result = None

            if accounts:
                result = self._app.acquire_token_silent(SCOPES, account=accounts[0])

            if not result:
                result = self._app.acquire_token_interactive(SCOPES)

            self._save_cache()

            if "access_token" not in result:
                err = result.get("error_description") or result.get("error", "Unknown error")
                raise RuntimeError(f"Authentication failed: {err}")

            return result["access_token"]

    def logout(self) -> None:
        with self._lock:
            for account in self._app.get_accounts():
                self._app.remove_account(account)
            if CACHE_PATH.exists():
                CACHE_PATH.unlink()
