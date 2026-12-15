
"""
ThermoForge - Engineering Analysis Studio
Module: Heat Transfer User Interface
Developer: Arnab Pramanik
"""

import math

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QLineEdit,
    QPushButton, QFormLayout, QFrame
)

from src.thermal.heat_transfer import (
    conduction, convection, radiation
)


class HeatTransferPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QLabel {
                background: transparent;
            }

            QLineEdit, QComboBox {
    background-color: #0B1120;
    color: #E2E8F0;
    border: 1px solid #334155;
    border-radius: 7px;
    padding: 3px 10px;
    min-height: 20px;
}

            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #38BDF8;
            }

            QComboBox QAbstractItemView {
                background-color: #162033;
                color: #E2E8F0;
                selection-background-color: #173554;
            }

            QFrame#analysisCard {
                background-color: #162033;
                border: 1px solid #334155;
                border-radius: 12px;
            }

            QPushButton#calculate {
                background-color: #0369A1;
                color: white;
                font-weight: bold;
                padding: 12px;
                text-align: center;
                border-radius: 8px;
            }

            QPushButton#calculate:hover {
                background-color: #0284C7;
            }

            QPushButton#reset {
                background-color: #334155;
                color: white;
                padding: 12px;
                text-align: center;
                border-radius: 8px;
            }

            QPushButton#reset:hover {
                background-color: #475569;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(18)

        heading = QLabel("Heat Transfer Analysis")
        heading.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        description = QLabel(
            "Calculate conduction, convection and radiation "
            "using analytical engineering equations."
        )
        description.setWordWrap(True)
        description.setStyleSheet("color: #94A3B8;")

        layout.addWidget(heading)
        layout.addWidget(description)

        card = QFrame()
        card.setObjectName("analysisCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(10)

        mode_label = QLabel("Heat Transfer Mechanism")
        card_layout.addWidget(mode_label)

        self.mode = QComboBox()
        self.mode.addItems([
            "Conduction",
            "Convection",
            "Radiation"
        ])
        card_layout.addWidget(self.mode)

        self.equation = QLabel()
        self.equation.setStyleSheet(
            "font-size: 22px; color: #38BDF8;"
            "font-weight: bold; padding: 10px;"
        )
        card_layout.addWidget(self.equation)

        self.form = QFormLayout()
        self.form.setHorizontalSpacing(20)
        self.form.setVerticalSpacing(16)

        self.coefficient_label = QLabel()
        self.coefficient = QLineEdit()

        self.area = QLineEdit()
        self.t1 = QLineEdit()
        self.t2 = QLineEdit()
        self.thickness = QLineEdit()

        self.thickness_label = QLabel(
            "Wall thickness (m)"
        )

        self.temperature_unit = QComboBox()
        self.temperature_unit.addItems([
            "Kelvin (K)",
            "Celsius (°C)"
        ])

        self.form.addRow(
            self.coefficient_label, self.coefficient
        )
        self.form.addRow(
            "Surface area (m²)", self.area
        )
        self.form.addRow(
            "Temperature unit", self.temperature_unit
        )
        self.form.addRow(
            "Temperature 1", self.t1
        )
        self.form.addRow(
            "Temperature 2", self.t2
        )
        self.form.addRow(
            self.thickness_label, self.thickness
        )

        card_layout.addLayout(self.form)

        buttons = QHBoxLayout()

        calculate_button = QPushButton("Calculate")
        calculate_button.setObjectName("calculate")
        calculate_button.clicked.connect(self.calculate)

        reset_button = QPushButton("Reset")
        reset_button.setObjectName("reset")
        reset_button.clicked.connect(self.reset_fields)

        buttons.addWidget(calculate_button)
        buttons.addWidget(reset_button)

        card_layout.addLayout(buttons)

        result_label = QLabel("Calculated Heat Transfer Rate")
        result_label.setStyleSheet("color: #94A3B8;")

        self.result = QLabel("0.000 W")
        self.result.setStyleSheet(
            "font-size: 34px; font-weight: bold;"
            "color: #38BDF8;"
        )

        self.status = QLabel("Ready for calculation.")
        self.status.setWordWrap(True)
        self.status.setStyleSheet("color: #94A3B8;")

        card_layout.addWidget(result_label)
        card_layout.addWidget(self.result)
        card_layout.addWidget(self.status)

        layout.addWidget(card)

        note = QLabel(
            "Analytical model | SI units | "
            "Steady-state heat transfer"
        )
        note.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        layout.addWidget(note)
        layout.addStretch()

        self.mode.currentIndexChanged.connect(
            self.update_mode
        )

        self.temperature_unit.currentIndexChanged.connect(
            self.invalidate_result
        )

        for field in [
            self.coefficient, self.area,
            self.t1, self.t2, self.thickness
        ]:
            field.textChanged.connect(
                self.invalidate_result
            )

        self.update_mode()

    def invalidate_result(self, *_):
        self.result.setText("— W")
        self.status.setText("Ready for calculation.")
        self.status.setStyleSheet("color: #94A3B8;")

    def update_mode(self, *_):

        mode = self.mode.currentText()

        if mode == "Conduction":
            self.equation.setText(
                "Q = k × A × (T₁ − T₂) / L"
            )
            self.coefficient_label.setText(
                "Thermal conductivity (W/m·K)"
            )

        elif mode == "Convection":
            self.equation.setText(
                "Q = h × A × (T₁ − T₂)"
            )
            self.coefficient_label.setText(
                "Heat transfer coefficient (W/m²·K)"
            )

        else:
            self.equation.setText(
                "Q = ε × σ × A × (T₁⁴ − T₂⁴)"
            )
            self.coefficient_label.setText(
                "Emissivity (0–1)"
            )

        is_conduction = mode == "Conduction"

        self.thickness.setVisible(is_conduction)
        self.thickness_label.setVisible(is_conduction)

        self.reset_fields()

    def reset_fields(self, *_):

        mode = self.mode.currentText()

        defaults = {
            "Conduction": ("200", "0.01"),
            "Convection": ("25", "0.1"),
            "Radiation": ("0.8", "0.1")
        }

        coefficient, area = defaults[mode]

        self.coefficient.setText(coefficient)
        self.area.setText(area)
        self.temperature_unit.setCurrentIndex(0)
        self.t1.setText("350")
        self.t2.setText("300")
        self.thickness.setText("0.05")

        self.invalidate_result()

    def calculate(self, *_):

        try:
            coefficient = float(self.coefficient.text())
            area = float(self.area.text())
            t1 = float(self.t1.text())
            t2 = float(self.t2.text())

            if self.temperature_unit.currentIndex() == 1:
                t1 += 273.15
                t2 += 273.15

            mode = self.mode.currentText()

            if mode == "Conduction":

                thickness = float(self.thickness.text())

                q = conduction(
                    coefficient, area, t1, t2, thickness
                )

            elif mode == "Convection":

                q = convection(
                    coefficient, area, t1, t2
                )

            else:

                q = radiation(
                    coefficient, area, t1, t2
                )

            if not math.isfinite(q):
                raise ValueError("Result is outside numerical range.")

            self.result.setText(f"{q:,.3f} W")

            self.status.setStyleSheet("color: #34D399;")

            if q > 0:
                self.status.setText(
                    "Calculation successful | Heat flows from T1 to T2."
                )
            elif q < 0:
                self.status.setText(
                    "Calculation successful | Heat flows from T2 to T1."
                )
            else:
                self.status.setText(
                    "Calculation successful | Zero net heat transfer."
                )

        except (ValueError, OverflowError, ZeroDivisionError) as error:

            self.result.setText("Invalid Input")
            self.status.setText(str(error))
            self.status.setStyleSheet("color: #F87171;")
