"""
Color theme definitions for YouTube Comment Scraper.
Modern dark theme with vibrant accent colors.
"""


class Colors:
    """Application color palette - Dark Premium Theme."""

    # Background colors
    BG_DARKEST = "#0a0a0f"
    BG_DARK = "#12121a"
    BG_MEDIUM = "#1a1a2e"
    BG_LIGHT = "#222240"
    BG_LIGHTER = "#2a2a4a"

    # Accent colors - Vibrant purple/blue gradient
    ACCENT_PRIMARY = "#7c3aed"
    ACCENT_SECONDARY = "#a855f7"
    ACCENT_TERTIARY = "#c084fc"
    ACCENT_HOVER = "#6d28d9"
    ACCENT_GLOW = "#8b5cf6"

    # Success / Error / Warning
    SUCCESS = "#10b981"
    SUCCESS_DARK = "#059669"
    ERROR = "#ef4444"
    ERROR_DARK = "#dc2626"
    WARNING = "#f59e0b"
    WARNING_DARK = "#d97706"
    INFO = "#3b82f6"

    # Text colors
    TEXT_PRIMARY = "#f1f5f9"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED = "#64748b"
    TEXT_ACCENT = "#c4b5fd"

    # Border colors
    BORDER_DEFAULT = "#2d2d50"
    BORDER_HOVER = "#4c4c80"
    BORDER_ACTIVE = "#7c3aed"

    # Gradient-like colors for sections
    GRADIENT_START = "#1e1b4b"
    GRADIENT_END = "#312e81"

    # Sidebar
    SIDEBAR_BG = "#0f0f1a"
    SIDEBAR_HOVER = "#1e1e35"
    SIDEBAR_ACTIVE = "#2d1b69"

    # Table
    TABLE_HEADER = "#1e1b4b"
    TABLE_ROW_EVEN = "#14142a"
    TABLE_ROW_ODD = "#1a1a30"
    TABLE_ROW_HOVER = "#252550"

    # Scrollbar
    SCROLLBAR_BG = "#1a1a2e"
    SCROLLBAR_THUMB = "#3d3d6b"
    SCROLLBAR_THUMB_HOVER = "#5555a0"


class Fonts:
    """Application font definitions."""

    FAMILY = "Segoe UI"
    FAMILY_MONO = "Consolas"

    TITLE_SIZE = 24
    SUBTITLE_SIZE = 14
    HEADING_SIZE = 16
    BODY_SIZE = 13
    SMALL_SIZE = 11
    TINY_SIZE = 10

    @staticmethod
    def title():
        return (Fonts.FAMILY, Fonts.TITLE_SIZE, "bold")

    @staticmethod
    def subtitle():
        return (Fonts.FAMILY, Fonts.SUBTITLE_SIZE)

    @staticmethod
    def heading():
        return (Fonts.FAMILY, Fonts.HEADING_SIZE, "bold")

    @staticmethod
    def body():
        return (Fonts.FAMILY, Fonts.BODY_SIZE)

    @staticmethod
    def body_bold():
        return (Fonts.FAMILY, Fonts.BODY_SIZE, "bold")

    @staticmethod
    def small():
        return (Fonts.FAMILY, Fonts.SMALL_SIZE)

    @staticmethod
    def tiny():
        return (Fonts.FAMILY, Fonts.TINY_SIZE)

    @staticmethod
    def mono():
        return (Fonts.FAMILY_MONO, Fonts.BODY_SIZE)
