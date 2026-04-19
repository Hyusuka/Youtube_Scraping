"""
Main Application Window - YT Comment Scraper.
Orchestrates all components and handles the scraping workflow.
"""

import os
import threading
from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk

from gui.themes.colors import Colors, Fonts
from gui.components.header import Header
from gui.components.url_input import URLInput
from gui.components.progress_panel import ProgressPanel
from gui.components.result_table import ResultTable
from gui.components.settings_dialog import SettingsDialog
from gui.components.sidebar import Sidebar

from core.youtube_scraper import YouTubeScraper, ScrapingResult
from core.excel_exporter import ExcelExporter
from utils.config import Config
from utils.helpers import extract_video_id, sanitize_filename


class App(ctk.CTk):
    """
    Main application window for YouTube Comment Scraper.

    Features:
    - Modern dark theme with accent colors
    - Sidebar navigation with history
    - URL input with validation
    - Real-time scraping progress
    - Comment preview table
    - One-click Excel download
    """

    APP_TITLE = "YT Comment Scraper"
    APP_VERSION = "2.0"
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 750
    MIN_WIDTH = 900
    MIN_HEIGHT = 600

    def __init__(self):
        super().__init__()

        # Configure window
        self.title(f"{self.APP_TITLE} v{self.APP_VERSION}")
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.minsize(self.MIN_WIDTH, self.MIN_HEIGHT)
        self.configure(fg_color=Colors.BG_DARKEST)

        # Set theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Center window on screen
        self._center_window()

        # Initialize services
        self.config = Config()
        self.scraper = YouTubeScraper(api_key=self.config.api_key)
        self.exporter = ExcelExporter()
        self._scraping_result: ScrapingResult | None = None
        self._scraping_thread: threading.Thread | None = None

        # Build UI
        self._build_ui()

        # Check if API key is configured
        self.after(500, self._check_api_key)

    def _center_window(self):
        """Center the window on the screen."""
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - self.WINDOW_WIDTH) // 2
        y = (screen_h - self.WINDOW_HEIGHT) // 2
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

    def _build_ui(self):
        """Build the main application UI layout."""
        # Main container
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # === SIDEBAR ===
        self.sidebar = Sidebar(
            self,
            config=self.config,
            on_nav_callback=self._on_nav,
        )
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")

        # === HEADER ===
        self.header = Header(self)
        self.header.grid(row=0, column=1, sticky="ew")

        # === MAIN CONTENT ===
        self.main_content = ctk.CTkScrollableFrame(
            self,
            fg_color=Colors.BG_DARKEST,
            scrollbar_button_color=Colors.SCROLLBAR_THUMB,
            scrollbar_button_hover_color=Colors.SCROLLBAR_THUMB_HOVER,
        )
        self.main_content.grid(row=1, column=1, sticky="nsew", padx=0, pady=0)

        # === URL INPUT ===
        self.url_input = URLInput(
            self.main_content,
            on_scrape_callback=self._start_scraping,
        )
        self.url_input.pack(fill="x", padx=20, pady=(15, 10))

        # === PROGRESS PANEL (hidden initially) ===
        self.progress_panel = ProgressPanel(
            self.main_content,
            on_cancel_callback=self._cancel_scraping,
        )
        # Don't pack yet - shown during scraping

        # === VIDEO INFO CARD (shown after scraping) ===
        self.video_info_frame = ctk.CTkFrame(
            self.main_content,
            fg_color=Colors.BG_MEDIUM,
            corner_radius=16,
        )
        # Don't pack yet - shown after scraping

        # === RESULT TABLE ===
        self.result_table = ResultTable(
            self.main_content,
            on_download_callback=self._download_excel,
        )
        self.result_table.pack(fill="both", expand=True, padx=20, pady=(10, 20))

    def _check_api_key(self):
        """Check if API key is configured, show prompt if not."""
        if not self.config.api_key:
            result = messagebox.askyesno(
                "API Key Required",
                "YouTube API Key belum diatur.\n\n"
                "Anda memerlukan API Key dari Google Cloud Console "
                "untuk menggunakan aplikasi ini.\n\n"
                "Buka Settings sekarang?",
                icon="warning",
            )
            if result:
                self._open_settings()

    def _on_nav(self, nav_id: str):
        """Handle sidebar navigation."""
        if nav_id == "settings":
            self._open_settings()
        elif nav_id == "home":
            pass  # Already on home
        elif nav_id == "history":
            pass  # History is shown in sidebar

    def _open_settings(self):
        """Open the settings dialog."""
        SettingsDialog(self, self.config, self.scraper)

    def _start_scraping(self, url: str):
        """Start the scraping process in a background thread."""
        # Check API key
        if not self.config.api_key:
            messagebox.showwarning(
                "API Key Required",
                "Silakan masukkan API Key terlebih dahulu di Settings.",
            )
            self._open_settings()
            return

        # Extract video ID
        video_id = extract_video_id(url)
        if not video_id:
            self.url_input.set_status("❌ Tidak bisa mengekstrak Video ID", Colors.ERROR)
            return

        # Update UI state
        self.url_input.set_loading(True)
        self.result_table.clear()
        self._scraping_result = None

        # Show progress panel
        self.progress_panel.reset()
        self.progress_panel.pack(fill="x", padx=20, pady=(0, 10),
                                  before=self.result_table)

        # Hide video info if showing
        self.video_info_frame.pack_forget()

        # Ensure scraper has current API key
        self.scraper.set_api_key(self.config.api_key)

        # Start background thread
        self._scraping_thread = threading.Thread(
            target=self._scrape_worker,
            args=(video_id,),
            daemon=True,
        )
        self._scraping_thread.start()

    def _scrape_worker(self, video_id: str):
        """Background worker for scraping comments."""
        try:
            result = self.scraper.fetch_all_comments(
                video_id=video_id,
                include_replies=self.config.include_replies,
                max_comments=self.config.max_comments,
                progress_callback=lambda c, t: self.after(
                    0, self._update_progress, c, t
                ),
                status_callback=lambda s: self.after(
                    0, self._update_status, s
                ),
            )

            self.after(0, self._on_scraping_complete, result)

        except Exception as e:
            self.after(0, self._on_scraping_error, str(e))

    def _update_progress(self, current: int, total: int):
        """Update progress bar (called from main thread)."""
        self.progress_panel.update_progress(current, total)

    def _update_status(self, status: str):
        """Update status text (called from main thread)."""
        self.progress_panel.update_status(status)

        # Also update stats
        if self._scraping_result is None and hasattr(self.scraper, '_cancel_flag'):
            pass  # Result not yet available

    def _on_scraping_complete(self, result: ScrapingResult):
        """Handle scraping completion."""
        self._scraping_result = result
        self.url_input.set_loading(False)

        if result.cancelled:
            self.progress_panel.set_cancelled()
        elif result.errors:
            self.progress_panel.set_error(result.errors[-1])
        else:
            self.progress_panel.set_complete()

        # Update progress stats
        self.progress_panel.update_stats(
            comments=len(result.comments),
            replies=len(result.replies),
        )

        # Show video info
        if result.video_info:
            self._show_video_info(result.video_info)

        # Populate result table
        self.result_table.set_data(result.comments, result.replies)

        # Add to history
        if result.video_info and not result.cancelled:
            self.config.add_to_history({
                "title": result.video_info.title,
                "video_id": result.video_info.video_id,
                "channel": result.video_info.channel,
                "total_comments": len(result.comments) + len(result.replies),
                "date": datetime.now().strftime("%d %b %Y"),
            })
            self.sidebar.refresh()

    def _on_scraping_error(self, error: str):
        """Handle scraping error."""
        self.url_input.set_loading(False)
        self.progress_panel.set_error(error)
        messagebox.showerror("Scraping Error", f"Terjadi error:\n\n{error}")

    def _cancel_scraping(self):
        """Cancel the ongoing scraping."""
        self.scraper.cancel()
        self.progress_panel.set_cancelled()

    def _show_video_info(self, video_info):
        """Display video information card."""
        # Clear previous content
        for widget in self.video_info_frame.winfo_children():
            widget.destroy()

        container = ctk.CTkFrame(self.video_info_frame, fg_color="transparent")
        container.pack(fill="x", padx=20, pady=15)
        container.grid_columnconfigure(1, weight=1)

        # Video icon
        icon = ctk.CTkFrame(
            container,
            fg_color=Colors.ACCENT_PRIMARY,
            corner_radius=10,
            width=50, height=50,
        )
        icon.grid(row=0, column=0, rowspan=2, padx=(0, 15), sticky="n")
        icon.pack_propagate(False)

        ctk.CTkLabel(
            icon, text="🎬",
            font=("Segoe UI", 20),
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Video title
        ctk.CTkLabel(
            container,
            text=video_info.title,
            font=Fonts.heading(),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
            wraplength=700,
        ).grid(row=0, column=1, sticky="w")

        # Video metadata
        from utils.helpers import format_number
        meta_text = (
            f"📺 {video_info.channel}  •  "
            f"👁 {format_number(video_info.view_count)} views  •  "
            f"👍 {format_number(video_info.like_count)} likes  •  "
            f"💬 {format_number(video_info.comment_count)} comments"
        )
        ctk.CTkLabel(
            container,
            text=meta_text,
            font=Fonts.small(),
            text_color=Colors.TEXT_SECONDARY,
            anchor="w",
        ).grid(row=1, column=1, sticky="w", pady=(2, 0))

        # Show the frame
        self.video_info_frame.pack(fill="x", padx=20, pady=(0, 10),
                                    before=self.result_table)

    def _download_excel(self):
        """Open save dialog and export to Excel."""
        if not self._scraping_result:
            messagebox.showwarning(
                "No Data",
                "Belum ada data untuk di-download. Scrape video terlebih dahulu.",
            )
            return

        # Generate default filename
        if self._scraping_result.video_info:
            title = sanitize_filename(self._scraping_result.video_info.title)
            default_name = f"YT_Comments_{title}"
        else:
            default_name = f"YT_Comments_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Open save dialog
        filepath = filedialog.asksaveasfilename(
            title="Simpan File Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            initialdir=self.config.default_save_dir,
            initialfile=default_name,
        )

        if not filepath:
            return  # User cancelled

        # Save directory preference
        self.config.default_save_dir = os.path.dirname(filepath)

        try:
            # Export to Excel
            saved_path = self.exporter.export(self._scraping_result, filepath)

            # Success notification
            result = messagebox.askyesno(
                "✅ Download Berhasil!",
                f"File Excel berhasil disimpan:\n\n"
                f"{saved_path}\n\n"
                f"📝 {len(self._scraping_result.comments):,} komentar\n"
                f"↩️ {len(self._scraping_result.replies):,} balasan\n\n"
                f"Buka file sekarang?",
            )

            if result:
                os.startfile(saved_path)

        except Exception as e:
            messagebox.showerror(
                "Export Error",
                f"Gagal menyimpan file Excel:\n\n{str(e)}",
            )
