
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget,
    QGridLayout
)
from PySide6.QtCore import Qt
from src.ui.heat_transfer_page import HeatTransferPage
from src.ui.heat_sink_page import HeatSinkPage
from src.ui.dimensionless_page import DimensionlessPage
from src.ui.material_database_page import MaterialDatabasePage
from src.ui.cfd_analyzer_page import CFDAnalyzerPage

from src.ui.report_generator_page import ReportGeneratorPage
from src.ui.release_refinement import AboutPage, app_icon
from src.ui.rc2_ui import panelize, prepare_class
from PySide6.QtWidgets import QComboBox
from src.ui.theme_manager import ThemeManager
for _cls in (HeatTransferPage, HeatSinkPage, DimensionlessPage):
    prepare_class(_cls)

class ThermoForge(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "ThermoForge | Engineering Analysis Studio"
        )
        self.setWindowIcon(app_icon())
        self.resize(1360, 850)
        self.setMinimumSize(1000, 650)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #0B1120;
                color: #E2E8F0;
                font-family: Segoe UI;
                font-size: 14px;
            }

            QFrame#sidebar {
                background-color: #111827;
                border-right: 1px solid #253247;
            }

            QFrame#card {
                background-color: #162033;
                border: 1px solid #29374D;
                border-radius: 12px;
            }
            QLabel {
    background-color: transparent;
}

            QPushButton {
                background-color: #173554;
                color: #E2E8F0;
                border: 1px solid #294766;
                padding: 7px 12px;
                text-align: center;
                border-radius: 6px;
            }
            QFrame#sidebar QPushButton {
                background-color: transparent;
                color: #94A3B8;
                border: none;
                padding: 14px;
                text-align: left;
                border-radius: 8px;
            }

            QPushButton:hover {
                background-color: #1E293B;
                color: #38BDF8;
            }

            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QPlainTextEdit, QTextEdit, QListWidget, QTableWidget {
                background: #162033; color: #E2E8F0; border: 1px solid #334155; border-radius: 5px;
                selection-background-color: #1D4E73;
            }
            QHeaderView::section {background: #1E293B; color: #BAE6FD; padding: 6px; border: 1px solid #334155;}
            QTabWidget::pane {border: 1px solid #334155;}
            QTabBar::tab {background: #162033; padding: 10px; color: #94A3B8;}
            QTabBar::tab:selected {background: #173554; color: #7DD3FC;}
            QScrollBar:vertical {background: #111827; width: 13px;}
            QScrollBar::handle:vertical {background: #475569; min-height: 24px; border-radius: 5px;}
            QPushButton:disabled {color: #64748B; background: #111827;}
            QFrame#sidebar QPushButton:hover {background-color: #1E293B; color: #38BDF8;}
            QFrame#sidebar QPushButton:checked {
                background-color: #173554;
                color: #38BDF8;
                font-weight: bold;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(16, 24, 16, 20)
        side_layout.setSpacing(8)

        logo = QLabel("ThermoForge")
        logo.setStyleSheet("""
            font-size: 27px;
            font-weight: bold;
            color: #38BDF8;
        """)

        subtitle = QLabel("ENGINEERING ANALYSIS STUDIO")
        subtitle.setStyleSheet(
            "font-size: 10px; color: #64748B;"
        )

        side_layout.addWidget(logo)
        side_layout.addWidget(subtitle)
        side_layout.addSpacing(30)

        self.pages = QStackedWidget()
        self.buttons = []

        modules = [
            "Dashboard",
            "Heat Transfer",
            "Heat Sink Analysis",
            "Dimensionless Numbers",
            "Material Database",
            "CFD Data Analyzer",
            "Report Generator",
            "About"
        ]

        for index, name in enumerate(modules):

            button = QPushButton(name)
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, i=index:
                self.switch_page(i)
            )

            side_layout.addWidget(button)
            self.buttons.append(button)

            if index == 0:
                self.pages.addWidget(
                    self.create_dashboard()
                )

            elif index == 1:
                self.pages.addWidget(
                    HeatTransferPage()
                )

            elif index == 2:
                self.pages.addWidget(
                    HeatSinkPage()
                )

            elif index == 3:
                self.pages.addWidget(
                    DimensionlessPage()
                )
            elif index == 4:
                self.pages.addWidget(
                    MaterialDatabasePage()
                )
            elif index == 5:
                self.pages.addWidget(
                    CFDAnalyzerPage()
                )
            elif index == 6:
                self.pages.addWidget(ReportGeneratorPage())
            elif index == 7:
                self.pages.addWidget(AboutPage())
            else:
                self.pages.addWidget(
                    self.create_placeholder(name)
                )

        side_layout.addStretch()
        appearance_label = QLabel("APPEARANCE")
        appearance_label.setStyleSheet(
            "font-size: 11px; font-weight: bold;"
            "color: #94A3B8;"
        )

        self.theme_selector = QComboBox()
        self.theme_selector.addItem("Follow System Theme", "system")
        self.theme_selector.addItem("Light Mode", "light")
        self.theme_selector.addItem("Dark Mode", "dark")
        self.theme_selector.setMinimumHeight(36)

        side_layout.addWidget(appearance_label)
        side_layout.addWidget(self.theme_selector)
        side_layout.addSpacing(12)

        version = QLabel("ThermoForge v1.0.0-rc2")
        version.setStyleSheet(
            "font-size: 11px; color: #64748B;"
        )

        developer = QLabel("Developed by Arnab Pramanik")
        developer.setStyleSheet(
            "font-size: 11px; color: #94A3B8;"
        )

        side_layout.addWidget(version)
        side_layout.addWidget(developer)

        layout.addWidget(sidebar)
        layout.addWidget(self.pages, 1)

        panelize(self)
        self.switch_page(0)
        self.theme_manager = ThemeManager(self)

        theme_index = self.theme_selector.findData(
            self.theme_manager.mode
        )

        self.theme_selector.setCurrentIndex(
            max(0, theme_index)
        )

        self.theme_selector.currentIndexChanged.connect(
            lambda _: self.theme_manager.apply(
                self.theme_selector.currentData()
            )
        )

        self.theme_manager.apply(
            self.theme_selector.currentData()
        )

        self.statusBar().showMessage(
            "System Ready | Offline Mode | Release Candidate"
        )

    def switch_page(self, index):
        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.buttons):
            button.setChecked(i == index)

    def create_dashboard(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        heading = QLabel("Engineering Dashboard")
        heading.setStyleSheet(
            "font-size: 32px; font-weight: bold;"
        )

        description = QLabel(
            "Your integrated workspace for thermal "
            "engineering and numerical analysis."
        )
        description.setStyleSheet("color: #94A3B8;")
        description.setWordWrap(True)

        layout.addWidget(heading)
        layout.addWidget(description)

        grid = QGridLayout()
        grid.setSpacing(18)

        cards = [
            (
                "01",
                "Heat Transfer",
                "Conduction, convection and radiation",
                "#38BDF8"
            ),
            (
                "02",
                "Heat Sink Analysis",
                "Fin efficiency and thermal resistance",
                "#F59E0B"
            ),
            (
                "03",
                "Dimensionless Numbers",
                "Reynolds, Nusselt, Prandtl and Biot",
                "#A78BFA"
            ),
            (
                "04",
                "Material Database",
                "Engineering material properties",
                "#34D399"
            ),
            (
                "05",
                "CFD Data Analyzer",
                "Import and visualize numerical data",
                "#F472B6"
            ),
            (
                "06",
                "Report Generator",
                "Export engineering analysis reports",
                "#60A5FA"
            )
        ]

        for i, (number, title, desc, color) in enumerate(cards):

            card = QFrame()
            card.setObjectName("card")
            card.setMinimumHeight(150)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 16, 20, 16)

            number_label = QLabel(number)
            number_label.setStyleSheet(
                f"font-size: 25px; color: {color};"
                "font-weight: bold;"
            )

            title_label = QLabel(title)
            title_label.setStyleSheet(
                "font-size: 17px; font-weight: bold;"
            )

            desc_label = QLabel(desc)
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet("color: #94A3B8;")

            open_button = QPushButton("Open Module")
            open_button.setStyleSheet(
                f"color: {color}; padding: 5px;"
            )
            open_button.clicked.connect(
                lambda checked=False, j=i+1:
                self.switch_page(j)
            )

            card_layout.addWidget(number_label)
            card_layout.addWidget(title_label)
            card_layout.addWidget(desc_label)
            card_layout.addWidget(open_button)

            grid.addWidget(card, i // 2, i % 2)

        layout.addLayout(grid)
        layout.addStretch()

        return page

    def create_placeholder(self, name):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 28, 32, 28)

        title = QLabel(name)
        title.setStyleSheet(
            "font-size: 32px; font-weight: bold;"
        )

        message = QLabel(
            "Module under development."
        )
        message.setStyleSheet("color: #94A3B8;")

        layout.addWidget(title)
        layout.addWidget(message)
        layout.addStretch()

        return page


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ThermoForge()
    window.show()
    sys.exit(app.exec())

# ThermoForge release refinement rc1

# ThermoForge release refinement rc2
