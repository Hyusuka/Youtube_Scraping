"""
Result Table component - Displays scraped comments in a scrollable table.
"""

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from gui.themes.colors import Colors, Fonts
from utils.helpers import truncate_text, format_date_short


class ResultTable(ctk.CTkFrame):
    """
    Scrollable table displaying scraped comments with download functionality.
    """

    def __init__(self, parent, on_download_callback=None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_MEDIUM, corner_radius=16, **kwargs)

        self.on_download = on_download_callback
        self._comments = []
        self._replies = []

        # Header row
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(15, 10))
        header_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header_frame,
            text="📋  Preview Komentar",
            font=Fonts.heading(),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.count_label = ctk.CTkLabel(
            header_frame,
            text="0 komentar",
            font=Fonts.small(),
            text_color=Colors.TEXT_MUTED,
        )
        self.count_label.grid(row=0, column=1, sticky="w", padx=(10, 0))

        # Download button
        self.download_btn = ctk.CTkButton(
            header_frame,
            text="📥  Download Excel",
            font=Fonts.body_bold(),
            width=170,
            height=38,
            corner_radius=10,
            fg_color=Colors.SUCCESS_DARK,
            hover_color=Colors.SUCCESS,
            text_color="#FFFFFF",
            command=self._on_download_click,
            state="disabled",
        )
        self.download_btn.grid(row=0, column=2, padx=(8, 0))

        # Tab view for Comments and Replies
        self.tab_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.tab_frame.pack(fill="x", padx=20, pady=(0, 5))

        self.tab_comments_btn = ctk.CTkButton(
            self.tab_frame,
            text="💬 Komentar",
            font=Fonts.body_bold(),
            width=130,
            height=32,
            corner_radius=8,
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color="#FFFFFF",
            command=lambda: self._switch_tab("comments"),
        )
        self.tab_comments_btn.pack(side="left", padx=(0, 5))

        self.tab_replies_btn = ctk.CTkButton(
            self.tab_frame,
            text="↩️ Balasan",
            font=Fonts.body_bold(),
            width=130,
            height=32,
            corner_radius=8,
            fg_color=Colors.BG_LIGHTER,
            hover_color=Colors.BORDER_HOVER,
            text_color=Colors.TEXT_SECONDARY,
            command=lambda: self._switch_tab("replies"),
        )
        self.tab_replies_btn.pack(side="left")

        self._current_tab = "comments"

        # Treeview table
        table_container = ctk.CTkFrame(self, fg_color=Colors.BG_DARK, corner_radius=12)
        table_container.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        # Configure Treeview style
        self._setup_treeview_style()

        # Create Treeview
        columns = ("no", "author", "comment", "likes", "date")
        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            style="Custom.Treeview",
            selectmode="browse",
        )

        # Define headings
        self.tree.heading("no", text="No", anchor="center")
        self.tree.heading("author", text="Username", anchor="w")
        self.tree.heading("comment", text="Komentar", anchor="w")
        self.tree.heading("likes", text="❤️ Likes", anchor="center")
        self.tree.heading("date", text="Tanggal", anchor="center")

        # Define column widths
        self.tree.column("no", width=50, minwidth=50, anchor="center")
        self.tree.column("author", width=150, minwidth=120, anchor="w")
        self.tree.column("comment", width=500, minwidth=300, anchor="w")
        self.tree.column("likes", width=80, minwidth=60, anchor="center")
        self.tree.column("date", width=120, minwidth=100, anchor="center")

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.tree.yview,
            style="Custom.Vertical.TScrollbar",
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)
        scrollbar.pack(side="right", fill="y", padx=(0, 2), pady=2)

        # Horizontal scrollbar
        h_scrollbar = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=self.tree.xview,
        )
        self.tree.configure(xscrollcommand=h_scrollbar.set)

    def _setup_treeview_style(self):
        """Configure custom Treeview styling."""
        style = ttk.Style()

        style.theme_use("default")

        # Treeview body
        style.configure(
            "Custom.Treeview",
            background=Colors.BG_DARK,
            foreground=Colors.TEXT_PRIMARY,
            fieldbackground=Colors.BG_DARK,
            borderwidth=0,
            font=("Segoe UI", 10),
            rowheight=32,
        )

        # Treeview headings
        style.configure(
            "Custom.Treeview.Heading",
            background=Colors.TABLE_HEADER,
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
            relief="flat",
        )

        style.map(
            "Custom.Treeview.Heading",
            background=[("active", Colors.GRADIENT_END)],
        )

        # Selected row
        style.map(
            "Custom.Treeview",
            background=[("selected", Colors.ACCENT_PRIMARY)],
            foreground=[("selected", "#FFFFFF")],
        )

        # Tags for alternating row colors
        # (applied after inserting items)

        # Scrollbar
        style.configure(
            "Custom.Vertical.TScrollbar",
            background=Colors.SCROLLBAR_BG,
            troughcolor=Colors.BG_DARK,
            borderwidth=0,
            arrowsize=0,
        )

    def _switch_tab(self, tab: str):
        """Switch between comments and replies tab."""
        self._current_tab = tab
        if tab == "comments":
            self.tab_comments_btn.configure(
                fg_color=Colors.ACCENT_PRIMARY,
                text_color="#FFFFFF",
            )
            self.tab_replies_btn.configure(
                fg_color=Colors.BG_LIGHTER,
                text_color=Colors.TEXT_SECONDARY,
            )
            self._populate_table(self._comments)
        else:
            self.tab_replies_btn.configure(
                fg_color=Colors.ACCENT_PRIMARY,
                text_color="#FFFFFF",
            )
            self.tab_comments_btn.configure(
                fg_color=Colors.BG_LIGHTER,
                text_color=Colors.TEXT_SECONDARY,
            )
            self._populate_table(self._replies)

    def _populate_table(self, comments):
        """Populate the treeview with comment data."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Insert comments
        for idx, comment in enumerate(comments, 1):
            tag = "even" if idx % 2 == 0 else "odd"
            self.tree.insert(
                "",
                "end",
                values=(
                    idx,
                    comment.author,
                    truncate_text(comment.text, 150),
                    comment.like_count,
                    format_date_short(comment.published_at),
                ),
                tags=(tag,),
            )

        # Apply tag colors
        self.tree.tag_configure("even", background=Colors.TABLE_ROW_EVEN)
        self.tree.tag_configure("odd", background=Colors.TABLE_ROW_ODD)

    def set_data(self, comments, replies):
        """Set the comment data and refresh table."""
        self._comments = comments
        self._replies = replies

        total = len(comments) + len(replies)
        self.count_label.configure(
            text=f"{len(comments):,} komentar • {len(replies):,} balasan"
        )

        if total > 0:
            self.download_btn.configure(state="normal")
        else:
            self.download_btn.configure(state="disabled")

        # Show current tab
        if self._current_tab == "comments":
            self._populate_table(self._comments)
        else:
            self._populate_table(self._replies)

    def _on_download_click(self):
        """Handle download button click."""
        if self.on_download:
            self.on_download()

    def clear(self):
        """Clear all data."""
        self._comments = []
        self._replies = []
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.count_label.configure(text="0 komentar")
        self.download_btn.configure(state="disabled")
