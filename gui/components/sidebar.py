"""
Sidebar component - Navigation, history, and statistics.
"""

import customtkinter as ctk
from gui.themes.colors import Colors, Fonts
from utils.helpers import truncate_text, format_date_short


class Sidebar(ctk.CTkFrame):
    """
    Application sidebar with navigation, scraping history, and stats.
    """

    def __init__(self, parent, config, on_nav_callback=None, **kwargs):
        super().__init__(
            parent,
            fg_color=Colors.SIDEBAR_BG,
            corner_radius=0,
            width=260,
            **kwargs,
        )
        self.pack_propagate(False)

        self.config = config
        self.on_nav = on_nav_callback
        self._active_nav = "home"

        self._build_ui()

    def _build_ui(self):
        """Build the sidebar UI."""
        # Navigation section
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="x", padx=12, pady=(15, 10))

        ctk.CTkLabel(
            nav_frame,
            text="MENU",
            font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_MUTED,
        ).pack(anchor="w", padx=8, pady=(0, 5))

        # Navigation buttons
        self.nav_buttons = {}
        nav_items = [
            ("home", "🏠", "Home"),
            ("history", "📜", "Riwayat"),
            ("settings", "⚙️", "Settings"),
        ]

        for nav_id, icon, label in nav_items:
            btn = self._create_nav_button(nav_frame, nav_id, icon, label)
            self.nav_buttons[nav_id] = btn

        # Set initial active
        self._set_active("home")

        # Separator
        ctk.CTkFrame(
            self, fg_color=Colors.BORDER_DEFAULT, height=1,
        ).pack(fill="x", padx=20, pady=10)

        # Stats section
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=12)

        ctk.CTkLabel(
            stats_frame,
            text="STATISTIK",
            font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_MUTED,
        ).pack(anchor="w", padx=8, pady=(0, 8))

        self.stats_container = ctk.CTkFrame(
            stats_frame,
            fg_color=Colors.BG_MEDIUM,
            corner_radius=12,
        )
        self.stats_container.pack(fill="x", padx=4)

        # Stats items
        self.total_scraped_label = self._create_stat_row(
            self.stats_container, "📊", "Total Scraped", "0"
        )
        self.total_videos_label = self._create_stat_row(
            self.stats_container, "🎬", "Video Processed", "0"
        )

        self._update_stats()

        # Separator
        ctk.CTkFrame(
            self, fg_color=Colors.BORDER_DEFAULT, height=1,
        ).pack(fill="x", padx=20, pady=10)

        # History section
        history_frame = ctk.CTkFrame(self, fg_color="transparent")
        history_frame.pack(fill="both", expand=True, padx=12)

        ctk.CTkLabel(
            history_frame,
            text="RIWAYAT TERBARU",
            font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_MUTED,
        ).pack(anchor="w", padx=8, pady=(0, 8))

        self.history_container = ctk.CTkScrollableFrame(
            history_frame,
            fg_color="transparent",
            scrollbar_button_color=Colors.SCROLLBAR_THUMB,
            scrollbar_button_hover_color=Colors.SCROLLBAR_THUMB_HOVER,
        )
        self.history_container.pack(fill="both", expand=True)

        self._populate_history()

        # Version info at bottom
        ctk.CTkLabel(
            self,
            text="YT Comment Scraper v2.0",
            font=Fonts.tiny(),
            text_color=Colors.TEXT_MUTED,
        ).pack(side="bottom", pady=(5, 12))

    def _create_nav_button(self, parent, nav_id, icon, label):
        """Create a navigation button."""
        btn = ctk.CTkButton(
            parent,
            text=f"  {icon}  {label}",
            font=Fonts.body(),
            height=38,
            corner_radius=10,
            anchor="w",
            fg_color="transparent",
            hover_color=Colors.SIDEBAR_HOVER,
            text_color=Colors.TEXT_SECONDARY,
            command=lambda: self._on_nav_click(nav_id),
        )
        btn.pack(fill="x", pady=1)
        return btn

    def _create_stat_row(self, parent, icon, label, value):
        """Create a stat row in the stats section."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=10, pady=4)
        frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            frame,
            text=f"{icon} {label}",
            font=Fonts.tiny(),
            text_color=Colors.TEXT_MUTED,
        ).grid(row=0, column=0, sticky="w")

        value_label = ctk.CTkLabel(
            frame,
            text=value,
            font=Fonts.body_bold(),
            text_color=Colors.TEXT_PRIMARY,
        )
        value_label.grid(row=0, column=1, sticky="e")

        return value_label

    def _on_nav_click(self, nav_id):
        """Handle navigation button click."""
        self._set_active(nav_id)
        if self.on_nav:
            self.on_nav(nav_id)

    def _set_active(self, nav_id):
        """Update active navigation state."""
        self._active_nav = nav_id
        for nid, btn in self.nav_buttons.items():
            if nid == nav_id:
                btn.configure(
                    fg_color=Colors.SIDEBAR_ACTIVE,
                    text_color=Colors.TEXT_PRIMARY,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=Colors.TEXT_SECONDARY,
                )

    def _update_stats(self):
        """Update statistics from history."""
        history = self.config.history
        total_comments = sum(h.get("total_comments", 0) for h in history)
        total_videos = len(history)

        self.total_scraped_label.configure(text=f"{total_comments:,}")
        self.total_videos_label.configure(text=str(total_videos))

    def _populate_history(self):
        """Populate history entries."""
        # Clear existing
        for widget in self.history_container.winfo_children():
            widget.destroy()

        history = self.config.history

        if not history:
            ctk.CTkLabel(
                self.history_container,
                text="Belum ada riwayat\nscraping",
                font=Fonts.small(),
                text_color=Colors.TEXT_MUTED,
                justify="center",
            ).pack(pady=20)
            return

        for entry in history[:15]:  # Show last 15
            self._create_history_entry(entry)

    def _create_history_entry(self, entry: dict):
        """Create a single history entry widget."""
        frame = ctk.CTkFrame(
            self.history_container,
            fg_color=Colors.BG_MEDIUM,
            corner_radius=8,
        )
        frame.pack(fill="x", pady=2)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=8, pady=6)

        # Title
        ctk.CTkLabel(
            inner,
            text=truncate_text(entry.get("title", "Unknown"), 30),
            font=Fonts.small(),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        ).pack(anchor="w")

        # Stats
        comments = entry.get("total_comments", 0)
        date = entry.get("date", "")
        ctk.CTkLabel(
            inner,
            text=f"💬 {comments:,} • {date}",
            font=Fonts.tiny(),
            text_color=Colors.TEXT_MUTED,
            anchor="w",
        ).pack(anchor="w")

    def refresh(self):
        """Refresh sidebar data."""
        self._update_stats()
        self._populate_history()
