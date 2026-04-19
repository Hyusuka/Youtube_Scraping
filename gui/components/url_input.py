"""
URL Input component - YouTube URL entry with validation and actions.
"""

import customtkinter as ctk
from gui.themes.colors import Colors, Fonts
from utils.helpers import is_valid_youtube_url


class URLInput(ctk.CTkFrame):
    """
    URL input panel with validation, paste button, and scrape trigger.
    """

    def __init__(self, parent, on_scrape_callback=None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_MEDIUM, corner_radius=16, **kwargs)

        self.on_scrape = on_scrape_callback
        self._is_loading = False

        # Section title
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=(18, 8))

        ctk.CTkLabel(
            title_frame,
            text="🔗  Masukkan Link YouTube",
            font=Fonts.heading(),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        ).pack(side="left")

        # Input row
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=20, pady=(0, 5))
        input_frame.grid_columnconfigure(0, weight=1)

        # URL Entry
        self.url_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="https://www.youtube.com/watch?v=...",
            font=Fonts.body(),
            height=45,
            corner_radius=10,
            border_width=2,
            border_color=Colors.BORDER_DEFAULT,
            fg_color=Colors.BG_LIGHT,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text_color=Colors.TEXT_MUTED,
        )
        self.url_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.url_entry.bind("<Return>", lambda e: self._on_scrape_click())
        self.url_entry.bind("<KeyRelease>", self._on_key_release)

        # Paste button
        self.paste_btn = ctk.CTkButton(
            input_frame,
            text="📋 Paste",
            font=Fonts.body_bold(),
            width=90,
            height=45,
            corner_radius=10,
            fg_color=Colors.BG_LIGHTER,
            hover_color=Colors.BORDER_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            command=self._paste_from_clipboard,
        )
        self.paste_btn.grid(row=0, column=1, padx=(0, 8))

        # Scrape button
        self.scrape_btn = ctk.CTkButton(
            input_frame,
            text="🚀  Scrape Comments",
            font=Fonts.body_bold(),
            width=180,
            height=45,
            corner_radius=10,
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color="#FFFFFF",
            command=self._on_scrape_click,
        )
        self.scrape_btn.grid(row=0, column=2)

        # Status / validation message
        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=Fonts.small(),
            text_color=Colors.TEXT_MUTED,
            anchor="w",
        )
        self.status_label.pack(fill="x", padx=24, pady=(2, 12))

    def _paste_from_clipboard(self):
        """Paste URL from clipboard."""
        try:
            clipboard_text = self.clipboard_get()
            if clipboard_text:
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, clipboard_text.strip())
                self._validate_url()
        except Exception:
            self.set_status("❌ Tidak bisa mengakses clipboard", Colors.ERROR)

    def _on_key_release(self, event=None):
        """Validate URL on key release."""
        self._validate_url()

    def _validate_url(self):
        """Validate the current URL and update visual feedback."""
        url = self.url_entry.get().strip()
        if not url:
            self.url_entry.configure(border_color=Colors.BORDER_DEFAULT)
            self.set_status("")
            return False

        if is_valid_youtube_url(url):
            self.url_entry.configure(border_color=Colors.SUCCESS)
            self.set_status("✅ URL YouTube valid", Colors.SUCCESS)
            return True
        else:
            self.url_entry.configure(border_color=Colors.ERROR)
            self.set_status("❌ URL YouTube tidak valid", Colors.ERROR)
            return False

    def _on_scrape_click(self):
        """Handle scrape button click."""
        if self._is_loading:
            return

        url = self.url_entry.get().strip()
        if not url:
            self.set_status("⚠️ Masukkan URL YouTube terlebih dahulu", Colors.WARNING)
            return

        if not is_valid_youtube_url(url):
            self.set_status("❌ URL YouTube tidak valid", Colors.ERROR)
            return

        if self.on_scrape:
            self.on_scrape(url)

    def set_loading(self, loading: bool):
        """Set loading state."""
        self._is_loading = loading
        if loading:
            self.scrape_btn.configure(
                text="⏳  Scraping...",
                fg_color=Colors.BG_LIGHTER,
                state="disabled",
            )
            self.url_entry.configure(state="disabled")
            self.paste_btn.configure(state="disabled")
        else:
            self.scrape_btn.configure(
                text="🚀  Scrape Comments",
                fg_color=Colors.ACCENT_PRIMARY,
                state="normal",
            )
            self.url_entry.configure(state="normal")
            self.paste_btn.configure(state="normal")

    def set_status(self, text: str, color: str = Colors.TEXT_MUTED):
        """Update status label."""
        self.status_label.configure(text=text, text_color=color)

    def get_url(self) -> str:
        """Get the current URL."""
        return self.url_entry.get().strip()

    def clear(self):
        """Clear the input field."""
        self.url_entry.delete(0, "end")
        self.set_status("")
        self.url_entry.configure(border_color=Colors.BORDER_DEFAULT)
