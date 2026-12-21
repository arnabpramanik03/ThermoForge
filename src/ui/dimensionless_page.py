from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QLineEdit,
    QPushButton, QFrame, QFormLayout,
    QMessageBox, QScrollArea
)

from src.thermal.dimensionless import (
    reynolds_number,
    prandtl_number,
    nusselt_number,
    biot_number,
    grashof_number,
    rayleigh_number,
    stanton_number,
    peclet_number,
    flow_regime,
    biot_interpretation
)
import numpy as np
import mplcursors
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

class DimensionlessPage(QWidget):

    def __init__(self):
        super().__init__()

        self.inputs = {}

        self.models = {
            "Reynolds Number": (
                "Re = ρVL / μ",
                reynolds_number,
                [
                    ("Fluid density (kg/m³)", "1.225"),
                    ("Velocity (m/s)", "2"),
                    ("Characteristic length (m)", "0.01"),
                    ("Dynamic viscosity (Pa·s)", "0.0000181")
                ],
                "Ratio of inertial forces to viscous forces."
            ),

            "Prandtl Number": (
                "Pr = μCp / k",
                prandtl_number,
                [
                    ("Dynamic viscosity (Pa·s)", "0.0000181"),
                    ("Specific heat (J/kg·K)", "1006"),
                    ("Thermal conductivity (W/m·K)", "0.026")
                ],
                "Ratio of momentum diffusivity to thermal diffusivity."
            ),

            "Nusselt Number": (
                "Nu = hL / k",
                nusselt_number,
                [
                    ("Convection coefficient (W/m²·K)", "25"),
                    ("Characteristic length (m)", "0.01"),
                    ("Fluid conductivity (W/m·K)", "0.026")
                ],
                "Ratio of convective to conductive heat transfer."
            ),

            "Biot Number": (
                "Bi = hLc / ks",
                biot_number,
                [
                    ("Convection coefficient (W/m²·K)", "25"),
                    ("Characteristic length V/As (m)", "0.001"),
                    ("Solid conductivity (W/m·K)", "200")
                ],
                "Ratio of internal to external thermal resistance."
            ),

            "Grashof Number": (
                "Gr = gβΔTL³ / ν²",
                grashof_number,
                [
                    ("Thermal expansion coefficient (1/K)", "0.00333"),
                    ("Temperature difference (K)", "50"),
                    ("Characteristic length (m)", "0.01"),
                    ("Kinematic viscosity (m²/s)", "0.000015")
                ],
                "Ratio of buoyancy to viscous forces in natural convection."
            ),

            "Rayleigh Number": (
                "Ra = Gr × Pr",
                rayleigh_number,
                [
                    ("Grashof number", "7259.4"),
                    ("Prandtl number", "0.7")
                ],
                "Characterizes buoyancy-driven convection."
            ),

            "Stanton Number": (
                "St = h / (ρVCp)",
                stanton_number,
                [
                    ("Convection coefficient (W/m²·K)", "25"),
                    ("Fluid density (kg/m³)", "1.225"),
                    ("Velocity (m/s)", "2"),
                    ("Specific heat (J/kg·K)", "1006")
                ],
                "Relates heat transfer to fluid thermal capacity."
            ),

            "Peclet Number": (
                "Pe = Re × Pr",
                peclet_number,
                [
                    ("Reynolds number", "1353.591"),
                    ("Prandtl number", "0.7")
                ],
                "Ratio of thermal advection to thermal diffusion."
            )
        }

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        title = QLabel("Dimensionless Numbers")
        title.setStyleSheet(
            "font-size: 32px; font-weight: bold;"
            "color: #F1F5F9;"
        )
        layout.addWidget(title)

        subtitle = QLabel(
            "Engineering fluid flow and thermal analysis "
            "using dimensionless parameters."
        )
        subtitle.setStyleSheet("color: #94A3B8;")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        card = QFrame()
        card.setObjectName("card")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(16)

        card_layout.addWidget(
            QLabel("Select Dimensionless Number")
        )

        self.selector = QComboBox()
        self.selector.addItems(list(self.models.keys()))
        card_layout.addWidget(self.selector)

        self.formula = QLabel()
        self.formula.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
            "color: #38BDF8; padding: 10px;"
        )
        card_layout.addWidget(self.formula)

        self.form = QFormLayout()
        self.form.setSpacing(12)
        card_layout.addLayout(self.form)

        buttons = QHBoxLayout()

        calculate_button = QPushButton("Calculate")
        calculate_button.setMinimumHeight(48)
        calculate_button.setStyleSheet(
            "background-color: #036B91;"
            "color: white; font-weight: bold;"
            "border-radius: 6px; padding: 6px 16px;"
        )
        calculate_button.clicked.connect(self.calculate)

        reset_button = QPushButton("Reset")
        reset_button.setMinimumHeight(48)
        reset_button.setStyleSheet(
            "background-color: #334155;"
            "color: white; border-radius: 6px;"
            "padding: 6px 16px;"
        )
        reset_button.clicked.connect(self.load_model)

        buttons.addWidget(calculate_button)
        buttons.addWidget(reset_button)

        card_layout.addLayout(buttons)

        card_layout.addWidget(
            QLabel("Calculated Dimensionless Number")
        )

        self.result = QLabel("—")
        self.result.setStyleSheet(
            "font-size: 40px; font-weight: bold;"
            "color: #38BDF8;"
        )
        card_layout.addWidget(self.result)
        self.figure = Figure(
            figsize=(8, 2),
            facecolor="#162033"
        )

        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(180)
        card_layout.addWidget(self.canvas)
        self.canvas.hide()


        self.interpretation = QLabel()
        self.interpretation.setWordWrap(True)
        self.interpretation.setStyleSheet(
            "color: #34D399; font-size: 16px;"
        )
        card_layout.addWidget(self.interpretation)

        self.description = QLabel()
        self.description.setWordWrap(True)
        self.description.setStyleSheet(
            "color: #94A3B8;"
        )
        card_layout.addWidget(self.description)

        layout.addWidget(card)

        footer = QLabel(
            "Analytical model | SI units | "
            "Dimensionless engineering parameters"
        )
        footer.setStyleSheet("color: #64748B;")
        layout.addWidget(footer)

        layout.addStretch()

        self.selector.currentTextChanged.connect(
            self.load_model
        )

        self.load_model()

    def load_model(self, *args):

        while self.form.rowCount():
            self.form.removeRow(0)

        self.inputs.clear()

        name = self.selector.currentText()

        formula, function, fields, description = (
            self.models[name]
        )

        self.formula.setText(formula)
        self.description.setText(description)

        for label, default in fields:

            field = QLineEdit(default)

            field.setStyleSheet(
                "background-color: #0E1521;"
                "color: #F1F5F9;"
                "border: 1px solid #334155;"
                "border-radius: 6px;"
                "padding: 5px 10px;"
                "min-height: 26px;"
                )

            self.form.addRow(label, field)
            self.inputs[label] = field

        self.result.setText("—")
        self.interpretation.setText(
            "Ready for calculation."
        )

    def draw_flow_regime(self, re):

        self.figure.clear()

        ax = self.figure.add_subplot(111)
        ax.set_facecolor("#162033")

        upper = max(6000, re * 1.2)

        ax.axvspan(0, 2300, color="#22C55E", alpha=0.25)
        ax.axvspan(2300, 4000, color="#F59E0B", alpha=0.25)
        ax.axvspan(4000, upper, color="#EF4444", alpha=0.25)

        ax.text(1150, 0.75, "Laminar",
                ha="center", color="#4ADE80")

        ax.text(3150, 0.75, "Transition",
                ha="center", color="#FBBF24")

        ax.text((4000 + upper) / 2, 0.75, "Turbulent",
                ha="center", color="#F87171")

        ax.axvline(re, color="#38BDF8",
                   linewidth=2.5, linestyle="--")

        ax.scatter(re, 0.4, color="#38BDF8",
                   s=80, zorder=5)

        ax.text(re, 0.25, f"Re = {re:,.2f}",
                ha="center", color="#38BDF8",
                fontsize=12, fontweight="bold")

        ax.set_xlim(0, upper)
        ax.set_ylim(0, 1)
        ax.set_yticks([])

        ax.set_xlabel("Reynolds Number", color="#CBD5E1")
        ax.tick_params(axis="x", colors="#CBD5E1")

        for spine in ax.spines.values():
            spine.set_color("#334155")

        self.figure.tight_layout()
        self.canvas.show()
        self.canvas.draw()
        
    def calculate(self):

        try:

            name = self.selector.currentText()

            function = self.models[name][1]

            values = [
                float(field.text())
                for field in self.inputs.values()
            ]

            result = function(*values)

            if abs(result) >= 1000000:
                formatted = f"{result:.4e}"

            elif 0 < abs(result) < 0.001:
                formatted = f"{result:.4e}"

            else:
                formatted = f"{result:,.4f}"

            self.result.setText(formatted)
            if name == "Reynolds Number":
                self.draw_flow_regime(result)
            else:
                self.canvas.hide()

            if name == "Reynolds Number":

                self.interpretation.setText(
                    "Circular pipe flow: "
                    + flow_regime(result)
                )
                self.draw_flow_regime(result)
            elif name == "Biot Number":

                self.interpretation.setText(
                    biot_interpretation(result)
                )

            else:

                self.interpretation.setText(
                    "Calculation completed successfully."
                )

        except Exception as error:

            self.result.setText("—")

            self.interpretation.setText(
                "Calculation failed."
            )

            QMessageBox.warning(
                self,
                "Calculation Error",
                str(error)
            )