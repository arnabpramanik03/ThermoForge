import re
from PySide6.QtCore import Qt, QSettings
from PySide6.QtWidgets import QApplication, QWidget

LIGHT_COLORS = {
    # Backgrounds
    "#0B1120": "#F1F5F9",
    "#0E1521": "#FFFFFF",
    "#111827": "#E2E8F0",
    "#162033": "#FFFFFF",
    "#173554": "#DBEAFE",
    "#1E293B": "#E2E8F0",

    # Borders
    "#253247": "#CBD5E1",
    "#29374D": "#CBD5E1",
    "#294766": "#BFDBFE",
    "#334155": "#CBD5E1",

    # Text
    "#E2E8F0": "#172033",
    "#CBD5E1": "#334155",
    "#94A3B8": "#475569",
    "#64748B": "#475569",
    "#A3A3A3": "#525252",
    "#475569": "#64748B",
    "#F1F5F9": "#0F172A",

    # Blue accents
    "#38BDF8": "#0369A1",
    "#7DD3FC": "#0369A1",
    "#BAE6FD": "#075985",
    "#60A5FA": "#1D4ED8",
    "#1D4E73": "#BFDBFE",
    "#164E63": "#CFFAFE",

    # Green accents
    "#12372A": "#DCFCE7",
    "#22C55E": "#15803D",
    "#34D399": "#047857",
    "#4ADE80": "#15803D",
    "#86EFAC": "#166534",

    # Purple accents
    "#2E2545": "#F3E8FF",
    "#A78BFA": "#7C3AED",
    "#C084FC": "#7E22CE",
    "#C4B5FD": "#6D28D9",

    # Red accents
    "#351B24": "#FEE2E2",
    "#EF4444": "#B91C1C",
    "#F87171": "#B91C1C",
    "#FCA5A5": "#991B1B",

    # Orange and yellow
    "#F59E0B": "#B45309",
    "#FB923C": "#C2410C",
    "#FBBF24": "#92400E",

    # Pink
    "#F472B6": "#BE185D",
}

LIGHT_LOOKUP = {
    key.lower(): value
    for key, value in LIGHT_COLORS.items()
}

COLOR_PATTERN = re.compile(
    r"#[0-9a-fA-F]{6}\b"
)

WHITE_TEXT_PATTERN = re.compile(
    r"(?<![\w-])color\s*:\s*(?:#ffffff\b|white\b)",
    re.IGNORECASE
)


class ThemeManager:

    def __init__(self, window):
        self.window = window

        self.settings = QSettings(
            "Arnab Pramanik",
            "ThermoForge"
        )

        self.mode = self.settings.value(
            "appearance/theme", "system"
        )

        self.original_styles = {}

        self.capture_styles()

        QApplication.styleHints().colorSchemeChanged.connect(
            self.system_theme_changed
        )

    def capture_styles(self):
        widgets = [self.window]
        widgets.extend(
            self.window.findChildren(QWidget)
        )

        for widget in widgets:
            self.original_styles[widget] = (
                widget.styleSheet()
            )

    def is_dark(self):
        if self.mode == "dark":
            return True

        if self.mode == "light":
            return False

        return (
            QApplication.styleHints().colorScheme()
            != Qt.ColorScheme.Light
        )

    def convert_style(self, original):
        converted = COLOR_PATTERN.sub(
            lambda match: LIGHT_LOOKUP.get(
                match.group().lower(),
                match.group()
            ),
            original
        )

        return converted

    def apply(self, mode=None):

        if mode is not None:
            self.mode = mode

        self.settings.setValue(
            "appearance/theme", self.mode
        )

        dark = self.is_dark()

        from PySide6.QtWidgets import (
            QLabel,
            QLineEdit,
            QComboBox,
            QAbstractSpinBox,
            QPushButton,
            QTextEdit,
            QPlainTextEdit
        )

        for widget, original in list(
            self.original_styles.items()
        ):
            try:
                if dark:
                    widget.setStyleSheet(original)
                    continue

                style = self.convert_style(original)

                if isinstance(widget, QLabel):
                    style = WHITE_TEXT_PATTERN.sub(
                        "color: #0F172A", style
                    )

                elif isinstance(
                    widget,
                    (
                        QLineEdit,
                        QComboBox,
                        QAbstractSpinBox,
                        QTextEdit,
                        QPlainTextEdit
                    )
                ):
                    style = WHITE_TEXT_PATTERN.sub(
                        "color: #172033", style
                    )

                elif isinstance(widget, QPushButton):
                    if widget.text().strip().lower() == "reset":
                        style = """
                            background-color: #E2E8F0;
                            color: #334155;
                            border: 1px solid #CBD5E1;
                            border-radius: 6px;
                            padding: 8px;
                            font-weight: bold;
                        """

                widget.setStyleSheet(style)

            except RuntimeError:
                self.original_styles.pop(
                    widget, None
                )

    def system_theme_changed(self, *args):
        if self.mode == "system":
            self.apply()