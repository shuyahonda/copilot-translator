"""Translation window (tkinter)."""

import threading
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

LANGUAGES = [
    "Japanese",
    "English",
    "Chinese (Simplified)",
    "Chinese (Traditional)",
    "Korean",
    "French",
    "German",
    "Spanish",
    "Portuguese",
    "Italian",
    "Russian",
    "Arabic",
    "Hindi",
]

BG = "#1e1e2e"
BG2 = "#2a2a3e"
FG = "#cdd6f4"
ACCENT = "#89b4fa"
BTN_BG = "#313244"
BTN_HOVER = "#45475a"
FONT_MAIN = ("Segoe UI", 10)
FONT_LABEL = ("Segoe UI", 9)


class TranslationWindow:
    def __init__(self, translate_fn: Callable[[str, str], str]):
        self._translate = translate_fn
        self._window: tk.Tk | None = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def show(self) -> None:
        if self._window and self._window.winfo_exists():
            self._window.deiconify()
            self._window.lift()
            self._window.focus_force()
            return
        self._build()

    def hide(self) -> None:
        if self._window and self._window.winfo_exists():
            self._window.withdraw()

    # ------------------------------------------------------------------
    # Window construction
    # ------------------------------------------------------------------

    def _build(self) -> None:
        win = tk.Tk()
        self._window = win

        win.title("Copilot Translator")
        win.geometry("700x480")
        win.minsize(600, 400)
        win.configure(bg=BG)
        win.protocol("WM_DELETE_WINDOW", self.hide)

        # Try to set a proper icon (silently skip if unavailable)
        try:
            win.iconbitmap(default="icon.ico")
        except Exception:
            pass

        self._setup_styles()
        self._build_toolbar(win)
        self._build_body(win)
        self._build_statusbar(win)

        win.mainloop()

    def _setup_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=BTN_BG, background=BTN_BG,
                         foreground=FG, selectbackground=ACCENT)
        style.configure("TButton", background=BTN_BG, foreground=FG, font=FONT_MAIN)
        style.map("TButton", background=[("active", BTN_HOVER)])

    def _build_toolbar(self, parent: tk.Tk) -> None:
        bar = tk.Frame(parent, bg=BG2, pady=6, padx=10)
        bar.pack(fill="x")

        tk.Label(bar, text="Translate to:", bg=BG2, fg=FG, font=FONT_LABEL).pack(
            side="left", padx=(0, 6)
        )

        self._lang_var = tk.StringVar(value="Japanese")
        combo = ttk.Combobox(
            bar,
            textvariable=self._lang_var,
            values=LANGUAGES,
            state="readonly",
            width=22,
        )
        combo.pack(side="left")

        self._translate_btn = tk.Button(
            bar,
            text="Translate",
            command=self._on_translate,
            bg=ACCENT,
            fg="#1e1e2e",
            font=("Segoe UI Semibold", 10),
            relief="flat",
            padx=12,
            cursor="hand2",
        )
        self._translate_btn.pack(side="left", padx=10)

        tk.Button(
            bar,
            text="Clear",
            command=self._on_clear,
            bg=BTN_BG,
            fg=FG,
            font=FONT_MAIN,
            relief="flat",
            padx=10,
            cursor="hand2",
        ).pack(side="left")

        tk.Button(
            bar,
            text="Copy result",
            command=self._on_copy,
            bg=BTN_BG,
            fg=FG,
            font=FONT_MAIN,
            relief="flat",
            padx=10,
            cursor="hand2",
        ).pack(side="right")

    def _build_body(self, parent: tk.Tk) -> None:
        body = tk.Frame(parent, bg=BG)
        body.pack(fill="both", expand=True, padx=10, pady=(8, 0))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(1, weight=1)

        # Labels
        tk.Label(body, text="Source text", bg=BG, fg=ACCENT, font=FONT_LABEL).grid(
            row=0, column=0, sticky="w", pady=(0, 2)
        )
        tk.Label(body, text="Translation", bg=BG, fg=ACCENT, font=FONT_LABEL).grid(
            row=0, column=1, sticky="w", padx=(6, 0), pady=(0, 2)
        )

        # Source text area
        self._src = tk.Text(
            body, bg=BG2, fg=FG, insertbackground=FG,
            font=FONT_MAIN, relief="flat", wrap="word", undo=True,
        )
        self._src.grid(row=1, column=0, sticky="nsew")
        self._src.bind("<Control-Return>", lambda _e: self._on_translate())

        # Divider
        tk.Frame(body, width=6, bg=BG).grid(row=1, column=0, sticky="e")

        # Translation output area
        self._dst = tk.Text(
            body, bg=BG2, fg=FG, insertbackground=FG,
            font=FONT_MAIN, relief="flat", wrap="word", state="disabled",
        )
        self._dst.grid(row=1, column=1, sticky="nsew", padx=(6, 0))

    def _build_statusbar(self, parent: tk.Tk) -> None:
        self._status_var = tk.StringVar(value="Ctrl+Enter to translate")
        bar = tk.Label(
            parent,
            textvariable=self._status_var,
            bg=BG2, fg=FG,
            font=FONT_LABEL,
            anchor="w",
            padx=10,
            pady=4,
        )
        bar.pack(fill="x", side="bottom")

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _on_translate(self) -> None:
        text = self._src.get("1.0", "end").strip()
        if not text:
            return

        self._translate_btn.config(state="disabled", text="Translating…")
        self._status_var.set("Calling Copilot…")

        lang = self._lang_var.get()
        threading.Thread(
            target=self._run_translation, args=(text, lang), daemon=True
        ).start()

    def _run_translation(self, text: str, lang: str) -> None:
        try:
            result = self._translate(text, lang)
            self._window.after(0, self._set_result, result)
        except Exception as exc:
            self._window.after(0, self._set_error, str(exc))

    def _set_result(self, result: str) -> None:
        self._dst.config(state="normal")
        self._dst.delete("1.0", "end")
        self._dst.insert("1.0", result)
        self._dst.config(state="disabled")
        self._translate_btn.config(state="normal", text="Translate")
        self._status_var.set("Done  •  Ctrl+Enter to translate again")

    def _set_error(self, message: str) -> None:
        self._translate_btn.config(state="normal", text="Translate")
        self._status_var.set(f"Error: {message}")
        messagebox.showerror("Translation error", message, parent=self._window)

    def _on_clear(self) -> None:
        self._src.delete("1.0", "end")
        self._dst.config(state="normal")
        self._dst.delete("1.0", "end")
        self._dst.config(state="disabled")
        self._status_var.set("Ctrl+Enter to translate")

    def _on_copy(self) -> None:
        result = self._dst.get("1.0", "end").strip()
        if result:
            self._window.clipboard_clear()
            self._window.clipboard_append(result)
            self._status_var.set("Copied to clipboard")
