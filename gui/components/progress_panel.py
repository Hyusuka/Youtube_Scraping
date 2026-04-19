"""
Progress Panel component - Shows scraping progress with animated bar.
"""

import customtkinter as ctk
from gui.themes.colors import Colors, Fonts


class ProgressPanel(ctk.CTkFrame):
    """
    Progress panel showing scraping status, progress bar, and statistics.
    """

    def __init__(self, parent, on_cancel_callback=None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_MEDIUM, corner_radius=16, **kwargs)

        self.on_cancel = on_cancel_callback
        self._is_visible = False

        # Container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="x", padx=20, pady=15)
        container.grid_columnconfigure(0, weight=1)

        # Status icon and text row
        status_row = ctk.CTkFrame(container, fg_color="transparent")
        status_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        status_row.grid_columnconfigure(1, weight=1)

        self.status_icon = ctk.CTkLabel(
            status_row,
            text="⏳",
            font=("Segoe UI", 18),
            text_color=Colors.ACCENT_SECONDARY,
        )
        self.status_icon.grid(row=0, column=0, padx=(0, 8))

        self.status_label = ctk.CTkLabel(
            status_row,
            text="Menunggu...",
            font=Fonts.body_bold(),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        )
        self.status_label.grid(row=0, column=1, sticky="w")

        # Cancel button
        self.cancel_btn = ctk.CTkButton(
            status_row,
            text="✕ Cancel",
            font=Fonts.small(),
            width=80,
            height=30,
            corner_radius=8,
            fg_color=Colors.ERROR_DARK,
            hover_color=Colors.ERROR,
            text_color="#FFFFFF",
            command=self._on_cancel_click,
        )
        self.cancel_btn.grid(row=0, column=2, padx=(8, 0))

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            container,
            height=12,
            corner_radius=6,
            fg_color=Colors.BG_LIGHT,
            progress_color=Colors.ACCENT_PRIMARY,
        )
        self.progress_bar.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        self.progress_bar.set(0)

        # Stats row
        stats_row = ctk.CTkFrame(container, fg_color="transparent")
        stats_row.grid(row=2, column=0, columnspan=2, sticky="ew")
        stats_row.grid_columnconfigure((0, 1, 2), weight=1)

        # Comments count
        self.comments_stat = self._create_stat(stats_row, "💬", "Komentar", "0", 0)
        # Replies count
        self.replies_stat = self._create_stat(stats_row, "↩️", "Balasan", "0", 1)
        # Progress percentage
        self.progress_stat = self._create_stat(stats_row, "📊", "Progress", "0%", 2)

    def _create_stat(self, parent, icon, label, value, col):
        """Create a stat display widget."""
        frame = ctk.CTkFrame(parent, fg_color=Colors.BG_LIGHT, corner_radius=10)
        frame.grid(row=0, column=col, sticky="ew", padx=3)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(padx=12, pady=8)

        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack()

        ctk.CTkLabel(
            top_row,
            text=icon,
            font=("Segoe UI", 14),
        ).pack(side="left", padx=(0, 4))

        ctk.CTkLabel(
            top_row,
            text=label,
            font=Fonts.tiny(),
            text_color=Colors.TEXT_MUTED,
        ).pack(side="left")

        value_label = ctk.CTkLabel(
            inner,
            text=value,
            font=Fonts.heading(),
            text_color=Colors.TEXT_PRIMARY,
        )
        value_label.pack()

        return value_label

    def _on_cancel_click(self):
        """Handle cancel button click."""
        if self.on_cancel:
            self.on_cancel()

    def update_progress(self, current: int, total: int):
        """Update progress bar and percentage."""
        if total > 0:
            progress = min(current / total, 1.0)
            self.progress_bar.set(progress)
            self.progress_stat.configure(text=f"{int(progress * 100)}%")
        else:
            self.progress_bar.set(0)
            self.progress_stat.configure(text="--")

    def update_status(self, text: str):
        """Update status text."""
        self.status_label.configure(text=text)

    def update_stats(self, comments: int = 0, replies: int = 0):
        """Update comment and reply counts."""
        self.comments_stat.configure(text=f"{comments:,}")
        self.replies_stat.configure(text=f"{replies:,}")

    def set_complete(self):
        """Set progress to complete state."""
        self.progress_bar.set(1.0)
        self.progress_stat.configure(text="100%")
        self.status_icon.configure(text="✅")
        self.status_label.configure(text="Scraping selesai!")
        self.cancel_btn.configure(state="disabled")

    def set_error(self, message: str = ""):
        """Set progress to error state."""
        self.status_icon.configure(text="❌")
        self.status_label.configure(text=message or "Terjadi error!")
        self.cancel_btn.configure(state="disabled")

    def set_cancelled(self):
        """Set progress to cancelled state."""
        self.status_icon.configure(text="⚠️")
        self.status_label.configure(text="Scraping dibatalkan")
        self.cancel_btn.configure(state="disabled")

    def reset(self):
        """Reset progress panel to initial state."""
        self.progress_bar.set(0)
        self.status_icon.configure(text="⏳")
        self.status_label.configure(text="Memulai scraping...")
        self.comments_stat.configure(text="0")
        self.replies_stat.configure(text="0")
        self.progress_stat.configure(text="0%")
        self.cancel_btn.configure(state="normal")
