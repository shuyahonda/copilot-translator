"""Windows system tray icon using pystray."""

import threading

from PIL import Image, ImageDraw
import pystray

from .copilot import CopilotClient
from .ui import TranslationWindow


def _make_icon() -> Image.Image:
    """Create a simple tray icon with the letter T on a blue background."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded square background (Microsoft blue)
    margin = 4
    draw.rounded_rectangle([margin, margin, size - margin, size - margin],
                            radius=10, fill=(0, 120, 212, 255))

    # Letter "T"
    draw.text((18, 10), "T", fill="white")

    return img


class TrayApp:
    def __init__(self, copilot: CopilotClient):
        self._copilot = copilot
        self._ui: TranslationWindow | None = None
        self._icon: pystray.Icon | None = None

    def run(self) -> None:
        """Start the system tray icon (blocking)."""
        menu = pystray.Menu(
            pystray.MenuItem("Open Translator", self._on_open, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._on_quit),
        )

        self._icon = pystray.Icon(
            name="copilot-translator",
            icon=_make_icon(),
            title="Copilot Translator",
            menu=menu,
        )
        self._icon.run(setup=self._on_setup)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _on_setup(self, icon: pystray.Icon) -> None:
        """Called once when the icon is ready."""
        icon.visible = True

    def _on_open(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        """Open (or bring to front) the translation window."""
        if self._ui is None:
            self._ui = TranslationWindow(self._copilot.translate)

        threading.Thread(target=self._ui.show, daemon=True).start()

    def _on_quit(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        if self._ui:
            self._ui.hide()
        icon.stop()
