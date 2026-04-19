"""
Settings Dialog component - API key configuration and app settings.
"""

import customtkinter as ctk
import threading
from gui.themes.colors import Colors, Fonts


class SettingsDialog(ctk.CTkToplevel):
    """
    Modal dialog for application settings.
    Handles API key input, validation, and other preferences.
    """

    def __init__(self, parent, config, scraper, **kwargs):
        super().__init__(parent, **kwargs)

        self.config = config
        self.scraper = scraper

        # Window settings
        self.title("⚙️ Settings")
        self.geometry("550x520")
        self.resizable(False, False)
        self.configure(fg_color=Colors.BG_DARK)

        # Make modal
        self.transient(parent)
        self.grab_set()

        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (550 // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (520 // 2)
        self.geometry(f"+{x}+{y}")

        self._build_ui()

    def _build_ui(self):
        """Build the settings UI."""
        # Scrollable container
        container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.SCROLLBAR_THUMB,
        )
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        ctk.CTkLabel(
            container,
            text="⚙️  Pengaturan Aplikasi",
            font=Fonts.title(),
            text_color=Colors.TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 20))

        # === API KEY SECTION ===
        self._create_section(container, "🔑  YouTube API Key")

        ctk.CTkLabel(
            container,
            text="Masukkan API Key dari Google Cloud Console.\n"
                 "Aktifkan YouTube Data API v3 di project Anda.",
            font=Fonts.small(),
            text_color=Colors.TEXT_MUTED,
            justify="left",
        ).pack(anchor="w", padx=5, pady=(0, 8))

        # API Key input
        key_frame = ctk.CTkFrame(container, fg_color="transparent")
        key_frame.pack(fill="x", pady=(0, 5))
        key_frame.grid_columnconfigure(0, weight=1)

        self.api_key_entry = ctk.CTkEntry(
            key_frame,
            placeholder_text="AIzaSy...",
            font=Fonts.mono(),
            height=40,
            corner_radius=8,
            border_width=2,
            border_color=Colors.BORDER_DEFAULT,
            fg_color=Colors.BG_LIGHT,
            text_color=Colors.TEXT_PRIMARY,
            show="•",
        )
        self.api_key_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        # Load existing key
        if self.config.api_key:
            self.api_key_entry.insert(0, self.config.api_key)

        # Show/Hide button
        self._show_key = False
        self.toggle_key_btn = ctk.CTkButton(
            key_frame,
            text="👁",
            width=40,
            height=40,
            corner_radius=8,
            fg_color=Colors.BG_LIGHTER,
            hover_color=Colors.BORDER_HOVER,
            command=self._toggle_key_visibility,
        )
        self.toggle_key_btn.grid(row=0, column=1)

        # Test & Save buttons
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(5, 5))

        self.test_btn = ctk.CTkButton(
            btn_frame,
            text="🧪  Test API Key",
            font=Fonts.body_bold(),
            height=36,
            corner_radius=8,
            fg_color=Colors.INFO,
            hover_color="#2563eb",
            text_color="#FFFFFF",
            command=self._test_api_key,
        )
        self.test_btn.pack(side="left", padx=(0, 8))

        self.save_api_btn = ctk.CTkButton(
            btn_frame,
            text="💾  Save API Key",
            font=Fonts.body_bold(),
            height=36,
            corner_radius=8,
            fg_color=Colors.SUCCESS_DARK,
            hover_color=Colors.SUCCESS,
            text_color="#FFFFFF",
            command=self._save_api_key,
        )
        self.save_api_btn.pack(side="left")

        # API Key status
        self.api_status_label = ctk.CTkLabel(
            container,
            text="",
            font=Fonts.small(),
            text_color=Colors.TEXT_MUTED,
        )
        self.api_status_label.pack(anchor="w", padx=5, pady=(0, 15))

        # === SCRAPING SETTINGS ===
        self._create_section(container, "🔧  Pengaturan Scraping")

        # Include replies
        self.include_replies_var = ctk.BooleanVar(value=self.config.include_replies)
        replies_check = ctk.CTkCheckBox(
            container,
            text="Sertakan balasan (replies)",
            font=Fonts.body(),
            text_color=Colors.TEXT_PRIMARY,
            variable=self.include_replies_var,
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            checkmark_color="#FFFFFF",
            border_color=Colors.BORDER_DEFAULT,
            command=self._on_settings_change,
        )
        replies_check.pack(anchor="w", padx=5, pady=(5, 10))

        # Max comments
        max_frame = ctk.CTkFrame(container, fg_color="transparent")
        max_frame.pack(fill="x", padx=5, pady=(0, 10))

        ctk.CTkLabel(
            max_frame,
            text="Batas komentar (0 = tanpa batas):",
            font=Fonts.body(),
            text_color=Colors.TEXT_PRIMARY,
        ).pack(side="left", padx=(0, 10))

        self.max_comments_entry = ctk.CTkEntry(
            max_frame,
            width=100,
            height=34,
            font=Fonts.body(),
            corner_radius=8,
            border_width=2,
            border_color=Colors.BORDER_DEFAULT,
            fg_color=Colors.BG_LIGHT,
            text_color=Colors.TEXT_PRIMARY,
        )
        self.max_comments_entry.pack(side="left")
        self.max_comments_entry.insert(0, str(self.config.max_comments))

        # === ABOUT ===
        self._create_section(container, "ℹ️  Tentang")

        about_text = (
            "YT Comment Scraper v2.0\n"
            "Dibuat dengan Python + CustomTkinter\n\n"
            "Library yang digunakan:\n"
            "• customtkinter - Modern GUI Framework\n"
            "• google-api-python-client - YouTube Data API\n"
            "• openpyxl - Excel File Writer\n"
            "• Pillow - Image Processing\n"
            "• PyInstaller - EXE Compiler"
        )

        ctk.CTkLabel(
            container,
            text=about_text,
            font=Fonts.small(),
            text_color=Colors.TEXT_SECONDARY,
            justify="left",
        ).pack(anchor="w", padx=5, pady=(5, 10))

        # Close button
        ctk.CTkButton(
            container,
            text="✕  Tutup",
            font=Fonts.body_bold(),
            height=40,
            corner_radius=10,
            fg_color=Colors.BG_LIGHTER,
            hover_color=Colors.BORDER_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            command=self.destroy,
        ).pack(fill="x", pady=(10, 0))

    def _create_section(self, parent, title: str):
        """Create a section header."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=(5, 5))

        ctk.CTkLabel(
            frame,
            text=title,
            font=Fonts.heading(),
            text_color=Colors.ACCENT_TERTIARY,
        ).pack(anchor="w")

        # Separator
        ctk.CTkFrame(
            frame,
            fg_color=Colors.BORDER_DEFAULT,
            height=1,
        ).pack(fill="x", pady=(4, 0))

    def _toggle_key_visibility(self):
        """Toggle API key visibility."""
        self._show_key = not self._show_key
        if self._show_key:
            self.api_key_entry.configure(show="")
            self.toggle_key_btn.configure(text="🙈")
        else:
            self.api_key_entry.configure(show="•")
            self.toggle_key_btn.configure(text="👁")

    def _test_api_key(self):
        """Test the API key in a background thread."""
        api_key = self.api_key_entry.get().strip()
        if not api_key:
            self.api_status_label.configure(
                text="⚠️ Masukkan API Key terlebih dahulu",
                text_color=Colors.WARNING,
            )
            return

        self.api_status_label.configure(
            text="🔄 Testing API Key...",
            text_color=Colors.TEXT_MUTED,
        )
        self.test_btn.configure(state="disabled")

        def test():
            is_valid, message = self.scraper.test_api_key(api_key)
            self.after(0, lambda: self._on_test_complete(is_valid, message))

        threading.Thread(target=test, daemon=True).start()

    def _on_test_complete(self, is_valid: bool, message: str):
        """Handle API key test completion."""
        color = Colors.SUCCESS if is_valid else Colors.ERROR
        self.api_status_label.configure(text=message, text_color=color)
        self.test_btn.configure(state="normal")

    def _save_api_key(self):
        """Save the API key to config."""
        api_key = self.api_key_entry.get().strip()
        if not api_key:
            self.api_status_label.configure(
                text="⚠️ Masukkan API Key terlebih dahulu",
                text_color=Colors.WARNING,
            )
            return

        self.config.api_key = api_key
        self.scraper.set_api_key(api_key)

        # Also save max comments
        self._save_max_comments()

        self.api_status_label.configure(
            text="✅ API Key berhasil disimpan!",
            text_color=Colors.SUCCESS,
        )

    def _save_max_comments(self):
        """Save max comments setting."""
        try:
            max_val = int(self.max_comments_entry.get().strip() or "0")
            self.config.max_comments = max(0, max_val)
        except ValueError:
            pass

    def _on_settings_change(self):
        """Handle settings change."""
        self.config.include_replies = self.include_replies_var.get()
