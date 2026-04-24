"""Entry point for Copilot Translator."""

import json
import sys
from pathlib import Path


def load_config() -> dict:
    path = Path(__file__).parent / "config.json"
    if not path.exists():
        print(
            "config.json not found.\n"
            "Copy config.json.example to config.json and fill in your Azure app details.",
            file=sys.stderr,
        )
        sys.exit(1)
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def main() -> None:
    config = load_config()

    from src.auth import AuthManager
    from src.copilot import CopilotClient
    from src.tray import TrayApp

    auth = AuthManager(
        client_id=config["client_id"],
        tenant_id=config["tenant_id"],
    )
    copilot = CopilotClient(auth)
    TrayApp(copilot).run()


if __name__ == "__main__":
    main()
