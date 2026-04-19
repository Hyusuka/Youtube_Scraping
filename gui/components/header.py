"""
Header component - App branding and title bar.
"""

import customtkinter as ctk
from gui.themes.colors import Colors, Fonts


class Header(ctk.CTkFrame):
    """Application header with logo text and version info."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_DARK, corner_radius=0, **kwargs)

        self.grid_columnconfigure(0, weight=1)

        # Main header container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="x", padx=20, pady=(15, 10))
        container.grid_columnconfigure(1, weight=1)

        # App icon (text-based)
        icon_frame = ctk.CTkFrame(
            container,
            fg_color=Colors.ACCENT_PRIMARY,
            corner_radius=12,
            width=48,
            height=48,
        )
        icon_frame.grid(row=0, column=0, rowspan=2, padx=(0, 15), sticky="w")
        icon_frame.pack_propagate(False)

        icon_label = ctk.CTkLabel(
            icon_frame,
            text="▶",
            font=("Segoe UI", 22, "bold"),
            text_color="#FFFFFF",
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Title
        title_label = ctk.CTkLabel(
            container,
            text="YT Comment Scraper",
            font=Fonts.title(),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        )
        title_label.grid(row=0, column=1, sticky="sw", pady=(0, 0))

        # Subtitle
        subtitle_label = ctk.CTkLabel(
            container,
            text="Scrape YouTube comments to Excel • v2.0",
            font=Fonts.small(),
            text_color=Colors.TEXT_MUTED,
            anchor="w",
        )
        subtitle_label.grid(row=1, column=1, sticky="nw", pady=(0, 0))

        # Separator line
        separator = ctk.CTkFrame(
            self,
            fg_color=Colors.ACCENT_PRIMARY,
            height=2,
            corner_radius=1,
        )
        separator.pack(fill="x", padx=0, pady=(5, 0))
