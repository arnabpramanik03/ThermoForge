
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QComboBox,
    QCheckBox,
    QPushButton,
    QFileDialog,
    QMessageBox
)

from src.visualization.graph_export import export_graph


class GraphExportDialog(QDialog):

    def __init__(
        self,
        figure,
        default_name="ThermoForge_Graph",
        parent=None
    ):

        super().__init__(parent)

        self.figure = figure
        self.default_name = default_name
        self.exported_path = None

        self.setWindowTitle(
            "ThermoForge | Graph Export Studio"
        )

        self.resize(620, 580)
        self.setMinimumWidth(500)

        self.setStyleSheet("""
            QDialog {
                background-color: #0E1521;
                color: #F1F5F9;
            }

            QLabel, QCheckBox {
                color: #CBD5E1;
                font-size: 13px;
            }

            QComboBox {
                background-color: #162033;
                color: #F1F5F9;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 10px;
                min-height: 20px;
            }

            QComboBox QAbstractItemView {
                background-color: #162033;
                color: #F1F5F9;
                selection-background-color: #164E63;
            }

            QPushButton {
                background-color: #164E63;
                color: #F1F5F9;
                border: 1px solid #38BDF8;
                border-radius: 6px;
                padding: 12px 24px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0369A1;
            }

            QCheckBox {
                spacing: 10px;
                padding: 5px;
            }
        """)

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            26, 26, 26, 26
        )

        layout.setSpacing(16)

        # Main heading
        title = QLabel(
            "Export Engineering Graph"
        )

        title.setStyleSheet("""
            font-size: 26px;
            font-weight: bold;
            color: #38BDF8;
        """)

        layout.addWidget(title)

        subtitle = QLabel(
            "Export high-quality engineering graphs "
            "for research papers, technical reports "
            "and professional presentations."
        )

        subtitle.setWordWrap(True)

        subtitle.setStyleSheet(
            "color: #94A3B8;"
        )

        layout.addWidget(subtitle)

        # Export settings
        form = QFormLayout()
        form.setSpacing(16)

        # File format
        self.format_combo = QComboBox()

        self.format_combo.addItem(
            "PNG - High Quality Image", "png"
        )

        self.format_combo.addItem(
            "SVG - Scalable Vector Graphics", "svg"
        )

        self.format_combo.addItem(
            "PDF - Portable Document Format", "pdf"
        )

        self.format_combo.addItem(
            "TIFF - Publication Image", "tiff"
        )

        self.format_combo.addItem(
            "JPEG - Compressed Image", "jpg"
        )

        form.addRow(
            "File Format",
            self.format_combo
        )

        # Image resolution
        self.dpi_combo = QComboBox()

        self.dpi_combo.addItem(
            "150 DPI - Standard", 150
        )

        self.dpi_combo.addItem(
            "300 DPI - High Quality", 300
        )

        self.dpi_combo.addItem(
            "600 DPI - Publication Quality", 600
        )

        self.dpi_combo.addItem(
            "1200 DPI - Ultra High Resolution", 1200
        )

        self.dpi_combo.setCurrentIndex(2)

        form.addRow(
            "Image Resolution",
            self.dpi_combo
        )

        # Graph theme
        self.theme_combo = QComboBox()

        self.theme_combo.addItem(
            "Publication White Theme", "white"
        )

        self.theme_combo.addItem(
            "ThermoForge Dark Theme", "dark"
        )

        form.addRow(
            "Graph Appearance",
            self.theme_combo
        )

        layout.addLayout(form)

        # Additional settings
        heading = QLabel(
            "Additional Export Settings"
        )

        heading.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #F1F5F9;
        """)

        layout.addWidget(heading)

        self.title_checkbox = QCheckBox(
            "Include graph title"
        )

        self.title_checkbox.setChecked(True)

        self.grid_checkbox = QCheckBox(
            "Include gridlines"
        )

        self.grid_checkbox.setChecked(True)

        self.transparent_checkbox = QCheckBox(
            "Transparent background"
        )

        layout.addWidget(
            self.title_checkbox
        )

        layout.addWidget(
            self.grid_checkbox
        )

        layout.addWidget(
            self.transparent_checkbox
        )

        # Format information
        self.format_information = QLabel()

        self.format_information.setWordWrap(True)

        self.format_information.setStyleSheet("""
            background-color: #162033;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 12px;
            color: #38BDF8;
        """)

        layout.addWidget(
            self.format_information
        )

        layout.addStretch()

        # Buttons
        button_layout = QHBoxLayout()

        button_layout.addStretch()

        cancel_button = QPushButton("Cancel")

        cancel_button.clicked.connect(
            self.reject
        )

        self.export_button = QPushButton(
            "Export Graph"
        )

        self.export_button.clicked.connect(
            self.save_graph
        )

        button_layout.addWidget(cancel_button)

        button_layout.addWidget(
            self.export_button
        )

        layout.addLayout(button_layout)

        # Connect format selection
        self.format_combo.currentIndexChanged.connect(
            self.update_format_information
        )

        self.update_format_information()

    # Update export information
    def update_format_information(self, *args):

        file_format = (
            self.format_combo.currentData()
        )

        descriptions = {

            "png":
                "PNG provides lossless raster graphics "
                "suitable for reports, Word documents "
                "and presentations.",

            "svg":
                "SVG provides scalable vector graphics. "
                "Text and graphical elements can remain "
                "editable in compatible applications.",

            "pdf":
                "PDF preserves vector graphics where "
                "possible and is suitable for "
                "technical documentation.",

            "tiff":
                "TIFF provides high-quality raster "
                "images commonly requested by "
                "scientific publishers.",

            "jpg":
                "JPEG provides smaller file sizes "
                "but uses lossy image compression."
        }

        self.format_information.setText(
            descriptions[file_format]
        )

        # DPI mainly affects raster output
        self.dpi_combo.setEnabled(
            file_format not in ("svg", "pdf")
        )

        # JPEG does not support transparency
        if file_format == "jpg":

            self.transparent_checkbox.setChecked(
                False
            )

            self.transparent_checkbox.setEnabled(
                False
            )

        else:

            self.transparent_checkbox.setEnabled(
                True
            )

    # Export the graph
    def save_graph(self):

        file_format = (
            self.format_combo.currentData()
        )

        filters = {
            "png": "PNG Image (*.png)",
            "svg": "SVG Vector (*.svg)",
            "pdf": "PDF Document (*.pdf)",
            "tiff": "TIFF Image (*.tiff)",
            "jpg": "JPEG Image (*.jpg)"
        }

        default_path = (
            Path.home() /
            f"{self.default_name}.{file_format}"
        )

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Engineering Graph",
            str(default_path),
            filters[file_format]
        )

        if not file_path:
            return

        final_path = Path(file_path)

        if final_path.suffix.lower() != (
            f".{file_format}"
        ):

            final_path = final_path.with_suffix(
                f".{file_format}"
            )

            if final_path.exists():

                confirmation = QMessageBox.question(
                    self,
                    "Confirm Overwrite",
                    "The selected file already exists. "
                    "Do you want to replace it?",
                    QMessageBox.StandardButton.Yes |
                    QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No
                )

                if confirmation != (
                    QMessageBox.StandardButton.Yes
                ):
                    return

        self.export_button.setEnabled(False)

        try:

            saved_path = export_graph(
                figure=self.figure,
                file_path=final_path,
                file_format=file_format,
                dpi=self.dpi_combo.currentData(),
                theme=self.theme_combo.currentData(),
                include_title=(
                    self.title_checkbox.isChecked()
                ),
                include_grid=(
                    self.grid_checkbox.isChecked()
                ),
                transparent=(
                    self.transparent_checkbox.isChecked()
                )
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Graph Export Failed",
                str(error)
            )

            return

        finally:

            self.export_button.setEnabled(True)

        self.exported_path = saved_path

        QMessageBox.information(
            self,
            "Graph Export Successful",
            "The engineering graph has been "
            "exported successfully.\n\n"
            f"Format: {file_format.upper()}\n\n"
            f"Saved to:\n{saved_path}"
        )

        self.accept()

