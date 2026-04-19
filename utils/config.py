"""
Configuration manager for YouTube Comment Scraper.
Handles API key storage, app settings, and scraping history.
"""

import json
import os
from pathlib import Path


class Config:
    """Manages application configuration stored in a local JSON file."""

    APP_NAME = "YTCommentScraper"
    CONFIG_FILENAME = "config.json"

    DEFAULT_CONFIG = {
        "api_key": "",
        "default_save_dir": "",
        "theme": "dark",
        "max_comments": 0,  # 0 = unlimited
        "include_replies": True,
        "auto_save": True,
        "history": [],
    }

    def __init__(self):
        self._config_dir = self._get_config_dir()
        self._config_path = os.path.join(self._config_dir, self.CONFIG_FILENAME)
        self._config = self._load_config()

    def _get_config_dir(self) -> str:
        """Get or create the configuration directory in AppData."""
        appdata = os.environ.get("APPDATA", os.path.expanduser("~"))
        config_dir = os.path.join(appdata, self.APP_NAME)
        os.makedirs(config_dir, exist_ok=True)
        return config_dir

    def _load_config(self) -> dict:
        """Load configuration from file, or create with defaults."""
        if os.path.exists(self._config_path):
            try:
                with open(self._config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                # Merge with defaults (in case new keys were added)
                merged = {**self.DEFAULT_CONFIG, **loaded}
                return merged
            except (json.JSONDecodeError, IOError):
                return self.DEFAULT_CONFIG.copy()
        return self.DEFAULT_CONFIG.copy()

    def save(self):
        """Save current configuration to file."""
        try:
            with open(self._config_path, "w", encoding="utf-8") as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving config: {e}")

    @property
    def api_key(self) -> str:
        return self._config.get("api_key", "")

    @api_key.setter
    def api_key(self, value: str):
        self._config["api_key"] = value
        self.save()

    @property
    def default_save_dir(self) -> str:
        saved_dir = self._config.get("default_save_dir", "")
        if saved_dir and os.path.isdir(saved_dir):
            return saved_dir
        return str(Path.home() / "Downloads")

    @default_save_dir.setter
    def default_save_dir(self, value: str):
        self._config["default_save_dir"] = value
        self.save()

    @property
    def include_replies(self) -> bool:
        return self._config.get("include_replies", True)

    @include_replies.setter
    def include_replies(self, value: bool):
        self._config["include_replies"] = value
        self.save()

    @property
    def max_comments(self) -> int:
        return self._config.get("max_comments", 0)

    @max_comments.setter
    def max_comments(self, value: int):
        self._config["max_comments"] = value
        self.save()

    @property
    def history(self) -> list:
        return self._config.get("history", [])

    def add_to_history(self, entry: dict):
        """Add a scraping entry to history. Keep last 50 entries."""
        history = self.history
        history.insert(0, entry)
        self._config["history"] = history[:50]
        self.save()

    def clear_history(self):
        """Clear all scraping history."""
        self._config["history"] = []
        self.save()

    def get(self, key: str, default=None):
        return self._config.get(key, default)

    def set(self, key: str, value):
        self._config[key] = value
        self.save()
