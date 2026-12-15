
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QFrame,
    QPushButton, QScrollArea, QWidget
)

from PySide6.QtCore import Qt


class MaterialDetailsDialog(QDialog):

    def __init__(self, material, parent=None):
        super().__init__(parent)

        self.material = material

        self.setWindowTitle("ThermoForge | Material Details")
        self.resize(780, 720)
        self.setMinimumSize(600, 500)

        self.setStyleSheet("""
            QDialog, QWidget {
                background-color: #0E1521;
                color: #F1F5F9;
            }

            QPushButton {
                background-color: #164E63;
                color: #F1F5F9;
                border: 1px solid #38BDF8;
                border-radius: 6px;
                padding: 10px 24px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0369A1;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(18)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        # Material name
        title = QLabel(material["name"])
        title.setWordWrap(True)

        title.setStyleSheet(
            "font-size: 30px;"
            "font-weight: bold;"
            "color: #38BDF8;"
        )

        layout.addWidget(title)

        subtitle = QLabel(
            f"Material Properties | {material['category']}"
        )

        subtitle.setStyleSheet(
            "font-size: 14px;"
            "color: #94A3B8;"
        )

        layout.addWidget(subtitle)

        # Primary thermal properties
        heading = QLabel("Primary Thermal Properties")
        heading.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
        )

        layout.addWidget(heading)

        grid = QGridLayout()
        grid.setSpacing(12)

        properties = [
            (
                "Thermal Conductivity",
                material.get("conductivity"),
                "W/(m\u00b7K)"
            ),
            (
                "Density",
                material.get("density"),
                "kg/m\u00b3"
            ),
            (
                "Specific Heat Capacity",
                material.get("specific_heat"),
                "J/(kg\u00b7K)"
            ),
            (
                "Thermal Diffusivity",
                material.get("thermal_diffusivity"),
                "m\u00b2/s"
            )
        ]

        for index, (name, value, unit) in enumerate(properties):

            card = self.create_property_card(
                name, value, unit
            )

            grid.addWidget(
                card,
                index // 2,
                index % 2
            )

        layout.addLayout(grid)

        # Additional engineering properties
        advanced_heading = QLabel(
            "Additional Engineering Properties"
        )

        advanced_heading.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
        )

        layout.addWidget(advanced_heading)

        advanced_properties = [
            (
                "Dynamic Viscosity",
                "dynamic_viscosity",
                "Pa\u00b7s"
            ),
            (
                "Thermal Expansion",
                "thermal_expansion",
                "K\u207b\u00b9"
            ),
            (
                "Melting Point",
                "melting_point",
                "K"
            ),
            (
                "Reference Temperature",
                "reference_temperature",
                "K"
            ),
            (
                "Material Grade",
                "material_grade",
                ""
            )
        ]

        for label, key, unit in advanced_properties:

            row = QHBoxLayout()

            name_label = QLabel(label)
            name_label.setStyleSheet(
                "color: #CBD5E1;"
            )

            value = material.get(key)

            if value is None or value == "":
                display = "N/A"
            else:
                display = f"{value} {unit}".strip()

            value_label = QLabel(display)

            value_label.setStyleSheet(
                "color: #38BDF8;"
                "font-weight: bold;"
            )

            row.addWidget(name_label)
            row.addStretch()
            row.addWidget(value_label)

            layout.addLayout(row)

        # Data source
        source_heading = QLabel("Data Source")

        source_heading.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
            "color: #38BDF8;"
        )

        layout.addWidget(source_heading)

        source = QLabel(
            material.get("source")
            or "Source not available"
        )

        source.setWordWrap(True)
        layout.addWidget(source)

        # Engineering notes
        notes_heading = QLabel("Engineering Notes")

        notes_heading.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
            "color: #38BDF8;"
        )

        layout.addWidget(notes_heading)

        notes = QLabel(
            material.get("notes")
            or "No additional notes available."
        )

        notes.setWordWrap(True)
        notes.setStyleSheet("color: #94A3B8;")

        layout.addWidget(notes)

        warning = QLabel(
            "Engineering Notice: Preliminary reference "
            "properties must be independently verified "
            "before professional engineering use."
        )

        warning.setWordWrap(True)

        warning.setStyleSheet(
            "color: #FBBF24;"
            "padding: 10px;"
            "border: 1px solid #475569;"
            "border-radius: 6px;"
        )

        layout.addWidget(warning)
        layout.addStretch()

        # Close button
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)

        button_layout.addWidget(close_button)
        main_layout.addLayout(button_layout)

    def create_property_card(self, name, value, unit):

        card = QFrame()

        card.setStyleSheet("""
            QFrame {
                background-color: #162033;
                border: 1px solid #334155;
                border-radius: 8px;
            }

            QLabel {
                background-color: transparent;
                border: none;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 14)

        name_label = QLabel(name)
        name_label.setWordWrap(True)
        name_label.setStyleSheet("color: #94A3B8;")

        if value is None:
            display = "N/A"

        elif isinstance(value, (int, float)):

            if 0 < abs(value) < 0.001:
                display = f"{value:.4e}"
            else:
                display = f"{value:,.6g}"

        else:
            display = str(value)

        value_label = QLabel(display)

        value_label.setStyleSheet(
            "font-size: 26px;"
            "font-weight: bold;"
            "color: #38BDF8;"
        )

        unit_label = QLabel(unit)
        unit_label.setStyleSheet("color: #CBD5E1;")

        layout.addWidget(name_label)
        layout.addWidget(value_label)
        layout.addWidget(unit_label)

        return card
