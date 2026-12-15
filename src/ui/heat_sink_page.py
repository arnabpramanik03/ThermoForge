
"""
ThermoForge - Heat Sink Analysis Interface
Developed by Arnab Pramanik
"""

import math
import mplcursors

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QMessageBox,
    QScrollArea, QSizePolicy, QLayout
)

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg as FigureCanvas
)

from src.thermal.heat_sink import (
    heat_sink_analysis,
    temperature_distribution
)


class HeatSinkPage(QWidget):

    def __init__(self):
        super().__init__()

        self.inputs = {}
        self.results = {}

        self.defaults = {
            "k": "200",
            "h": "25",
            "length": "10",
            "width": "10",
            "thickness": "0.8",
            "fins": "5",
            "area": "100",
            "tb": "350",
            "ta": "300"
        }

        self.build_ui()

    def build_ui(self):

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        outer.addWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(18)
        layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)

        title = QLabel("Heat Sink Analysis")
        title.setStyleSheet(
            "font-size: 32px; font-weight: bold;"
            "color: #F1F5F9;"
        )

        layout.addWidget(title)

        subtitle = QLabel(
            "Analytical thermal performance "
            "of rectangular plate-fin heat sinks."
        )

        subtitle.setStyleSheet(
            "font-size: 15px; color: #94A3B8;"
        )

        layout.addWidget(subtitle)

        # INPUT PANEL

        panel = QFrame()
        panel.setObjectName("card")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(22, 22, 22, 22)
        panel_layout.setSpacing(15)

        heading = QLabel(
            "Geometry & Operating Parameters"
        )

        heading.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
            "color: #38BDF8;"
        )

        panel_layout.addWidget(heading)

        fields = [
            ("k", "Thermal conductivity (W/m·K)"),
            ("h", "Convection coefficient (W/m²·K)"),
            ("length", "Fin height (mm)"),
            ("width", "Fin width (mm)"),
            ("thickness", "Fin thickness (mm)"),
            ("fins", "Number of fins"),
            ("area", "Base area (mm²)"),
            ("tb", "Base temperature (K)"),
            ("ta", "Ambient temperature (K)")
        ]

        grid = QGridLayout()
        grid.setHorizontalSpacing(20)
        grid.setVerticalSpacing(12)

        for i, (key, label) in enumerate(fields):

            field_label = QLabel(label)

            field_label.setStyleSheet(
                "color: #CBD5E1; font-size: 13px;"
            )

            field = QLineEdit(self.defaults[key])

            field.setStyleSheet("""
                QLineEdit {
                    background-color: #0E1521;
                    color: #F1F5F9;
                    border: 1px solid #334155;
                    border-radius: 6px;
                    padding: 7px;
                }

                QLineEdit:focus {
                    border: 1px solid #38BDF8;
                }
            """)

            field.setMinimumHeight(36)
            self.inputs[key] = field

            row = i // 2
            col = (i % 2) * 2

            grid.addWidget(field_label, row, col)
            grid.addWidget(field, row, col + 1)

        panel_layout.addLayout(grid)

        # BUTTONS

        buttons = QHBoxLayout()

        calculate = QPushButton("Calculate")
        reset = QPushButton("Reset")

        for button in (calculate, reset):
            button.setMinimumHeight(48)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        calculate.setStyleSheet("""
            QPushButton {
                background-color: #086B98;
                color: white;
                font-weight: bold;
                border-radius: 7px;
                padding: 6px 12px;
            }

            QPushButton:hover {
                background-color: #0284C7;
            }
        """)

        reset.setStyleSheet("""
            QPushButton {
                background-color: #334155;
                color: white;
                border-radius: 7px;
                padding: 6px 12px;
            }

            QPushButton:hover {
                background-color: #475569;
            }
        """)

        calculate.clicked.connect(self.calculate)
        reset.clicked.connect(self.reset)

        buttons.addWidget(calculate)
        buttons.addWidget(reset)

        panel_layout.addLayout(buttons)
        layout.addWidget(panel)

        # RESULT CARDS

        result_grid = QGridLayout()
        result_grid.setSpacing(12)

        result_fields = [
            ("fin_efficiency", "Fin Efficiency"),
            ("total_heat", "Total Heat Dissipation"),
            ("thermal_resistance", "Thermal Resistance"),
            ("fin_effectiveness", "Fin Effectiveness"),
            ("overall_efficiency", "Overall Efficiency"),
            ("single_fin_heat", "Single Fin Heat Transfer")
        ]

        for i, (key, name) in enumerate(result_fields):

            card = QFrame()
            card.setObjectName("card")
            card.setMinimumHeight(100)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 15, 18, 15)

            label = QLabel(name)
            label.setStyleSheet(
                "color: #94A3B8; font-size: 14px;"
            )

            value = QLabel("—")
            value.setStyleSheet(
                "color: #38BDF8;"
                "font-size: 27px;"
                "font-weight: bold;"
            )

            self.results[key] = value

            card_layout.addWidget(label)
            card_layout.addWidget(value)

            result_grid.addWidget(
                card, i // 3, i % 3
            )

        layout.addLayout(result_grid)

        # TEMPERATURE GRAPH

        graph_card = QFrame()
        graph_card.setObjectName("card")

        graph_layout = QVBoxLayout(graph_card)

        graph_title = QLabel(
            "Fin Temperature Distribution"
        )

        graph_title.setStyleSheet(
            "color: #F1F5F9;"
            "font-size: 19px;"
            "font-weight: bold;"
        )

        graph_layout.addWidget(graph_title)

        self.figure = Figure(
            figsize=(8, 3),
            facecolor="#162033"
        )

        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(340)

        graph_layout.addWidget(self.canvas)
        layout.addWidget(graph_card)

        self.status = QLabel(
            "Ready for calculation."
        )

        self.status.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addWidget(self.status)

        footer = QLabel(
            "Analytical model | Steady-state | "
            "Rectangular plate fins | SI units"
        )

        footer.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        layout.addWidget(footer)

        self.draw_graph()

    def calculate(self):

        try:

            v = {
                key: float(field.text())
                for key, field in self.inputs.items()
            }

            if not all(
                math.isfinite(x) for x in v.values()
            ):
                raise ValueError(
                    "Enter finite numerical values."
                )

            if v["fins"] < 1 or not v["fins"].is_integer():
                raise ValueError(
                    "Number of fins must be a positive integer."
                )

            if min(v["tb"], v["ta"]) < 0:
                raise ValueError(
                    "Kelvin temperatures cannot be negative."
                )

            k = v["k"]
            h = v["h"]

            # Convert millimetres to metres

            length = v["length"] / 1000
            width = v["width"] / 1000
            thickness = v["thickness"] / 1000

            fins = int(v["fins"])

            # Convert mm² to m²

            area = v["area"] / 1_000_000

            tb = v["tb"]
            ta = v["ta"]

            r = heat_sink_analysis(
                k, h, length, width,
                thickness, fins, area, tb, ta
            )

            units = {
                "fin_efficiency": "%",
                "total_heat": " W",
                "thermal_resistance": " K/W",
                "fin_effectiveness": "",
                "overall_efficiency": "%",
                "single_fin_heat": " W"
            }

            for key, label in self.results.items():

                label.setText(
                    f"{r[key]:.3f}{units[key]}"
                )

            x, temperatures = temperature_distribution(
                k, h, length, width,
                thickness, tb, ta
            )

            x_mm = [
                position * 1000
                for position in x
            ]

            self.draw_graph(x_mm, temperatures)

            self.status.setText(
                "Calculation completed successfully."
            )

            self.status.setStyleSheet(
                "color: #34D399;"
            )

        except Exception as error:

            for label in self.results.values():
                label.setText("—")

            self.draw_graph()

            self.status.setText(
                "Calculation failed. Check input values."
            )

            self.status.setStyleSheet(
                "color: #F87171;"
            )

            QMessageBox.warning(
                self,
                "Calculation Error",
                str(error)
            )

    def draw_graph(self, x=None, temperatures=None):

        if getattr(self, "_graph_cursor", None) is not None:
            self._graph_cursor.remove()
            self._graph_cursor = None

        self.figure.clear()
        self.figure.patch.set_facecolor("#162033")

        ax = self.figure.add_subplot(111)
        ax.set_facecolor("#0E1521")

        ax.set_xlabel(
            "Fin Position (mm)",
            color="#CBD5E1"
        )

        ax.set_ylabel(
            "Temperature (K)",
            color="#CBD5E1"
        )

        ax.tick_params(colors="#94A3B8")

        for spine in ax.spines.values():
            spine.set_color("#334155")

        ax.grid(
            True,
            color="#334155",
            linestyle="--",
            alpha=0.5
        )

        if x is not None and temperatures is not None:

            line, = ax.plot(
                x,
                temperatures,
                color="#38BDF8",
                linewidth=2.5,
                marker="o",
                markersize=6,
                markevery=max(1, len(x) // 10),
                markerfacecolor="#38BDF8",
                markeredgecolor="#E2E8F0",
                markeredgewidth=0.8,
                label="Fin temperature"
            )

            self._graph_cursor = mplcursors.cursor(
                line,
                hover=mplcursors.HoverMode.Transient
            )

            @self._graph_cursor.connect("add")
            def show_tooltip(sel):

                position, temperature = sel.target

                sel.annotation.set_text(
                    f"Position: {position:.2f} mm\n"
                    f"Temperature: {temperature:.3f} K"
                )

                sel.annotation.get_bbox_patch().set(
                    facecolor="#162033",
                    edgecolor="#38BDF8",
                    alpha=0.95
                )

                sel.annotation.set_color("#FFFFFF")

            legend = ax.legend(
                facecolor="#162033",
                edgecolor="#334155"
            )

            for text in legend.get_texts():
                text.set_color("#CBD5E1")

        self.figure.tight_layout()
        self.canvas.draw()

    def reset(self):

        for key, field in self.inputs.items():
            field.setText(self.defaults[key])

        for label in self.results.values():
            label.setText("—")

        self.draw_graph()

        self.status.setText(
            "Ready for calculation."
        )

        self.status.setStyleSheet(
            "color: #94A3B8;"
        )
