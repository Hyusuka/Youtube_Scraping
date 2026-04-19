"""
YT Comment Scraper - Main Entry Point

A professional desktop application for scraping YouTube video comments
and exporting them to Excel files.

Libraries used:
- customtkinter: Modern GUI framework (dark theme)
- google-api-python-client: YouTube Data API v3
- openpyxl: Excel file creation & styling
- Pillow: Image processing
- PyInstaller: .exe compilation

Author: YT Comment Scraper Team
Version: 2.0
"""

import sys
import os

# Add project root to path for imports when running as .exe
if getattr(sys, 'frozen', False):
    # Running as compiled .exe
    os.chdir(os.path.dirname(sys.executable))
else:
    # Running as script
    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)


def main():
    """Launch the YT Comment Scraper application."""
    from gui.app import App

    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
