"""ThermoForge UI helpers, branding and validation. No database access."""
import math
import re
import base64
from PySide6.QtGui import QValidator, QIcon, QPixmap
from PySide6.QtWidgets import QDoubleSpinBox,QWidget,QVBoxLayout,QLabel,QFrame
from PySide6.QtCore import Qt
ICON_DATA = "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"

def app_icon():
    p=QPixmap()
    p.loadFromData(base64.b64decode(ICON_DATA),"PNG")
    return QIcon(p)

class ScientificSpinBox(QDoubleSpinBox):
    def textFromValue(self,value):
        return f"{value:.4g}"
    def valueFromText(self,text):
        return float(text.strip())
    def validate(self,text,pos):
        t=text.strip()
        if not t or re.fullmatch(r'[+]?\d*(?:\.\d*)?(?:[eE][+-]?)?',t) and (t in ('+','.') or t.endswith(('e','E','e+','E+','e-','E-'))):
            return QValidator.State.Intermediate,text,pos
        try:
            v=float(t)
            state=QValidator.State.Acceptable if math.isfinite(v) and self.minimum()<=v<=self.maximum() else QValidator.State.Intermediate
        except ValueError:state=QValidator.State.Invalid
        return state,text,pos
    def fixup(self,text):
        return self.textFromValue(self.value())


class AboutPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(16)

        icon = QLabel()
        icon.setPixmap(app_icon().pixmap(84, 84))
        layout.addWidget(icon)

        title = QLabel("ThermoForge")
        title.setStyleSheet(
            "font-size:34px;font-weight:bold;color:#38BDF8"
        )
        layout.addWidget(title)

        subtitle = QLabel(
            "Engineering Analysis Studio | v1.0.0 release candidate 2"
        )
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        description = QLabel(
            "Offline desktop workspace for heat transfer, heat sinks, "
            "dimensionless numbers, materials, CFD post-processing "
            "and reporting."
        )
        description.setWordWrap(True)
        layout.addWidget(description)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(separator)

        team = QLabel("Development Team")
        team.setStyleSheet(
            "font-size:20px;font-weight:bold;color:#38BDF8"
        )
        layout.addWidget(team)

        developer = QLabel(
            "<b>Arnab Pramanik</b><br>"
            "Founder &amp; Lead Developer<br>"
            "Mechanical Engineering | GKCIET<br>"
            '<a style="color:#38BDF8;" '
            'href="https://github.com/arnabpramanik03">'
            "GitHub: @arnabpramanik03</a>"
        )
        developer.setTextFormat(Qt.TextFormat.RichText)
        developer.setOpenExternalLinks(True)
        developer.setWordWrap(True)
        layout.addWidget(developer)

        collaborator = QLabel(
            "<b>Alipsa Basu</b><br>"
            "Research &amp; Development Contributor<br>"
            "Project Collaborator<br>"
            "Mechanical Engineering | GKCIET<br>"
            '<a style="color:#38BDF8;" '
            'href="https://github.com/alipsabasu25">'
            "GitHub: @alipsabasu25</a>"
        )
        collaborator.setTextFormat(Qt.TextFormat.RichText)
        collaborator.setOpenExternalLinks(True)
        collaborator.setWordWrap(True)
        layout.addWidget(collaborator)

        separator2 = QFrame()
        separator2.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(separator2)

        for text in (
            "Engineering outputs depend on valid inputs, applicable "
            "models and verified material properties. Verify results "
            "independently; this is not a CFD solver or a certified "
            "design tool.",

            "Designed for engineering education, academic research, "
            "thermal analysis, and numerical data visualization."
        ):
            label = QLabel(text)
            label.setWordWrap(True)
            layout.addWidget(label)

        layout.addStretch()


# ThermoForge release refinement rc2
