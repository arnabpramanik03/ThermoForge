
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QStyle, QStyleOptionViewItem
from PySide6.QtWidgets import (
    QFileDialog, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QComboBox,
    QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView,
    QScrollArea, QFrame,
    QPushButton, QMessageBox, QDialog
)


from PySide6.QtCore import Qt, QEvent
import math

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

from src.materials.material_database import get_database_materials
from src.ui.material_details_dialog import MaterialDetailsDialog
from src.ui.material_editor_dialog import MaterialEditorDialog
from src.ui.graph_export_dialog import GraphExportDialog

from src.materials.custom_materials import (
    add_custom_material,
    update_custom_material,
    delete_custom_material
)
from pathlib import Path

from src.materials.material_export import (
    export_materials_excel,
    export_materials_csv
)


# Display name, SI unit, and whether zero/negative values are meaningful.
COMPARISON_PROPERTIES = {
    "conductivity": ("Thermal Conductivity", "W/m·K", False),
    "density": ("Density", "kg/m³", False),
    "specific_heat": ("Specific Heat Capacity", "J/kg·K", False),
    "thermal_diffusivity": ("Thermal Diffusivity", "m²/s", False),
    "dynamic_viscosity": ("Dynamic Viscosity", "Pa·s", False),
    "thermal_expansion": ("Thermal Expansion Coefficient", "K⁻¹", True),
    "melting_point": ("Melting Point", "K", False),
}


class MaterialDatabasePage(QWidget):

    def __init__(self):
        super().__init__()

        self.materials = get_database_materials()
        self.selected_material_ids = set()
        self.filtered_materials = []
        self.plotted_materials = []

        # Main page layout
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        # Main scrolling area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scroll.verticalScrollBar().setSingleStep(35)

        self.scroll.setFocusPolicy(
            Qt.FocusPolicy.StrongFocus
        )

        # Page content
        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        self.scroll.setWidget(content)
        outer_layout.addWidget(self.scroll)

        # Page title
        title = QLabel("Material Database")

        title.setStyleSheet(
            "font-size: 32px;"
            "font-weight: bold;"
            "color: #F1F5F9;"
        )

        layout.addWidget(title)

        # Page subtitle
        subtitle = QLabel(
            "Engineering material properties and "
            "thermal performance comparison."
        )

        subtitle.setStyleSheet("color: #94A3B8;")
        subtitle.setWordWrap(True)

        layout.addWidget(subtitle)

        # Material management controls
        management_layout = QHBoxLayout()
        management_layout.setSpacing(12)

        self.add_button = QPushButton("+ Add Material")
        self.edit_button = QPushButton("Edit Material")
        self.delete_button = QPushButton("Delete Material")

        for button in [
            self.add_button,
            self.edit_button,
            self.delete_button
        ]:
            button.setMinimumHeight(42)

            button.setStyleSheet("""
                QPushButton {
                    background-color: #164E63;
                    color: #F1F5F9;
                    border: 1px solid #38BDF8;
                    border-radius: 6px;
                    padding: 8px 18px;
                    font-weight: bold;
                }

                QPushButton:hover {
                    background-color: #0369A1;
                }
            """)

        self.delete_button.setStyleSheet("""
            QPushButton {
                background-color: #351B24;
                color: #FCA5A5;
                border: 1px solid #EF4444;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #991B1B;
                color: white;
            }
        """)

        management_layout.addWidget(self.add_button)
        management_layout.addWidget(self.edit_button)
        management_layout.addWidget(self.delete_button)
        management_layout.addStretch()

        layout.addLayout(management_layout)

        # Material export controls
        export_layout = QHBoxLayout()
        export_layout.setSpacing(12)

        self.export_excel_button = QPushButton(
            "Export Excel (.xlsx)"
        )

        self.export_csv_button = QPushButton(
            "Export CSV (.csv)"
        )

        self.export_excel_button.setMinimumHeight(40)
        self.export_csv_button.setMinimumHeight(40)

        self.export_excel_button.setStyleSheet("""
            QPushButton {
                background-color: #12372A;
                color: #86EFAC;
                border: 1px solid #22C55E;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #166534;
                color: white;
            }
        """)

        self.export_csv_button.setStyleSheet("""
            QPushButton {
                background-color: #162033;
                color: #38BDF8;
                border: 1px solid #38BDF8;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0369A1;
                color: white;
            }
        """)

        export_layout.addWidget(
            self.export_excel_button
        )

        export_layout.addWidget(
            self.export_csv_button
        )

        self.export_graph_button = QPushButton(
            "Export Graph"
        )

        self.export_graph_button.setMinimumHeight(40)

        self.export_graph_button.setStyleSheet("""
            QPushButton {
                background-color: #2E2545;
                color: #C4B5FD;
                border: 1px solid #A78BFA;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #6D28D9;
                color: white;
            }
        """)

        export_layout.addWidget(
            self.export_graph_button
        )

        export_layout.addStretch()

        layout.addLayout(export_layout)



        # Search and category filters
        filters = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search materials...")
        self.search.setMinimumHeight(42)

        self.category = QComboBox()
        self.category.setMinimumHeight(42)
        self.category.addItem("All Categories")

        categories = sorted({
            m["category"] for m in self.materials
        })

        self.category.addItems(categories)

        filters.addWidget(self.search, 2)
        filters.addWidget(self.category, 1)

        layout.addLayout(filters)

        # Material counter
        self.counter = QLabel()

        self.counter.setStyleSheet(
            "color: #38BDF8; font-weight: bold;"
        )

        layout.addWidget(self.counter)

        # Comparison selections are separate from the highlighted row
        # used for editing/deleting a single material.
        selection_controls = QHBoxLayout()
        self.selection_count = QLabel("0 materials selected for comparison")
        self.selection_count.setStyleSheet("color: #38BDF8;")
        self.selection_count.setWordWrap(True)
        self.clear_selection_button = QPushButton("Clear Selection")
        self.clear_selection_button.setMinimumHeight(38)
        selection_controls.addWidget(self.selection_count, 1)
        selection_controls.addWidget(self.clear_selection_button)
        layout.addLayout(selection_controls)

        selection_help = QLabel(
            "Tick the checkbox next to each material name to compare it. "
            "Click a material name to view its details. Selections are retained when you search or change categories."
        )
        selection_help.setWordWrap(True)
        selection_help.setStyleSheet("color: #94A3B8;")
        layout.addWidget(selection_help)

        # Material properties table
        self.table = QTableWidget()
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "Material (tick to compare)",
            "Category",
            "Conductivity (W/m\u00b7K)",
            "Density (kg/m\u00b3)",
            "Specific Heat (J/kg\u00b7K)",
            "Diffusivity (m\u00b2/s)"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )

        self.table.setColumnWidth(0, 270)
        self.table.setColumnWidth(1, 140)
        self.table.setColumnWidth(2, 200)
        self.table.setColumnWidth(3, 170)
        self.table.setColumnWidth(4, 220)
        self.table.setColumnWidth(5, 180)

        self.table.horizontalHeader().setStretchLastSection(True)

        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(420)

        self.table.setVerticalScrollMode(
            QAbstractItemView.ScrollMode.ScrollPerPixel
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #0E1521;
                alternate-background-color: #162033;
                color: #F1F5F9;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }

            QHeaderView::section {
                background-color: #1E293B;
                color: #38BDF8;
                padding: 10px;
                font-weight: bold;
                border: none;
            }

            QTableWidget::item {
                padding: 8px;
            }

            QTableWidget::item:focus {
                outline: none;
                border: none;
            }

            QTableWidget::item:selected {
                background-color: #164E63;
            }
        """)

        layout.addWidget(self.table)
        self.table.cellClicked.connect(
            self.on_material_name_clicked
        )
        self.add_button.clicked.connect(self.add_material)
        self.edit_button.clicked.connect(self.edit_material)
        self.delete_button.clicked.connect(self.delete_material)
        self.export_excel_button.clicked.connect(self.export_excel)
        self.export_csv_button.clicked.connect(self.export_csv)
        self.export_graph_button.clicked.connect(
            self.export_current_graph
        )

        # Graph heading and comparison controls
        self.graph_title = QLabel("Thermal Conductivity Comparison")
        self.graph_title.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #F1F5F9;"
        )
        layout.addWidget(self.graph_title)

        self.graph_subtitle = QLabel()
        self.graph_subtitle.setStyleSheet("color: #94A3B8;")
        self.graph_subtitle.setWordWrap(True)
        layout.addWidget(self.graph_subtitle)

        property_controls = QHBoxLayout()
        property_controls.addWidget(QLabel("Comparison Property:"))
        self.graph_property = QComboBox()
        self.graph_property.setMinimumHeight(38)

        for key, (label, unit, _) in COMPARISON_PROPERTIES.items():
            self.graph_property.addItem(f"{label} ({unit})", key)

        property_controls.addWidget(self.graph_property, 1)
        layout.addLayout(property_controls)

        graph_controls = QHBoxLayout()

        self.graph_mode = QComboBox()
        self.graph_mode.addItems([
            "Top 10", "Top 20", "Bottom 10", "Selected Materials"
        ])
        self.graph_mode.setMinimumHeight(38)

        self.graph_scale = QComboBox()
        self.graph_scale.addItems(["Linear", "Logarithmic"])
        self.graph_scale.setMinimumHeight(38)

        graph_controls.addWidget(QLabel("Graph Display:"))
        graph_controls.addWidget(self.graph_mode, 1)
        graph_controls.addWidget(QLabel("Axis Scale:"))
        graph_controls.addWidget(self.graph_scale, 1)
        layout.addLayout(graph_controls)

        self.export_scope = QLabel()
        self.export_scope.setWordWrap(True)
        self.export_scope.setStyleSheet("color: #94A3B8;")
        layout.addWidget(self.export_scope)

        # Matplotlib graph
        self.figure = Figure(
            figsize=(10, 5),
            facecolor="#162033"
        )

        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(420)

        self.canvas.setFocusPolicy(
            Qt.FocusPolicy.NoFocus
        )

        layout.addWidget(self.canvas)

        # Engineering note
        note = QLabel(
            "Reference properties | SI units | "
            "Preliminary representative values; "
            "source verification pending. Properties vary "
            "with temperature and material grade."
        )

        note.setStyleSheet("color: #94A3B8;")
        note.setWordWrap(True)

        layout.addWidget(note)
        layout.addStretch()

        # Keep table scrolling independent; forward wheel events from
        # other controls and the graph to the outer scrolling page.
        for widget in (
            self.canvas, self.category, self.search, content, title,
            subtitle, self.counter, self.graph_title, self.graph_subtitle,
            self.graph_mode, self.graph_scale, self.graph_property,
            self.selection_count, self.clear_selection_button,
            selection_help, self.export_scope, note,
            self.add_button, self.edit_button, self.delete_button,
            self.export_excel_button, self.export_csv_button,
            self.export_graph_button
        ):
            widget.installEventFilter(self)

        self.search.textChanged.connect(self.update_database)
        self.category.currentTextChanged.connect(self.update_database)
        self.graph_mode.currentTextChanged.connect(self.refresh_graph)
        self.graph_scale.currentTextChanged.connect(self.refresh_graph)
        self.graph_property.currentIndexChanged.connect(self.refresh_graph)
        self.table.itemChanged.connect(self.on_material_checked)
        self.clear_selection_button.clicked.connect(self.clear_comparison_selection)

        # Load the initial table and graph exactly once.
        self.update_database()

    # ==========================================
    # Main page mouse-wheel event handling
    # ==========================================

    def eventFilter(self, watched, event):

        if event.type() == QEvent.Type.Wheel:

            # Preserve normal scrolling in an open dropdown
            if isinstance(watched, QComboBox) and watched.view().isVisible():
                return super().eventFilter(watched, event)

            scrollbar = self.scroll.verticalScrollBar()

            pixel_delta = event.pixelDelta().y()
            angle_delta = event.angleDelta().y()

            if pixel_delta != 0:
                movement = pixel_delta

            elif angle_delta != 0:
                movement = round(angle_delta / 120 * 105)

            else:
                return super().eventFilter(watched, event)

            scrollbar.setValue(
                scrollbar.value() - movement
            )

            event.accept()

            return True

        return super().eventFilter(watched, event)

    # ==========================================
    # Update material database
    # ==========================================

    def update_database(self, *args):
        search = self.search.text().strip().casefold()
        category = self.category.currentText()

        self.filtered_materials = [
            m for m in self.materials
            if search in m["name"].casefold()
            and (category == "All Categories" or m["category"] == category)
        ]

        self.counter.setText(
            f"{len(self.filtered_materials)} materials available"
        )
        previous_state = self.table.blockSignals(True)
        try:
            self.table.clearContents()
            self.table.setRowCount(len(self.filtered_materials))

            for row, material in enumerate(self.filtered_materials):
                alpha = material.get("thermal_diffusivity")
                values = [
                    material["name"], material["category"],
                    material.get("conductivity"), material.get("density"),
                    material.get("specific_heat"),
                    f"{alpha:.4e}" if alpha is not None else "N/A"
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(
                        "N/A" if value is None else str(value)
                    )

                    if column == 0:
                        item.setData(Qt.ItemDataRole.UserRole, material["id"])
                        item.setFlags(
                            (item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                            & ~Qt.ItemFlag.ItemIsEditable
                        )
                        item.setCheckState(
                            Qt.CheckState.Checked
                            if material["id"] in self.selected_material_ids
                            else Qt.CheckState.Unchecked
                        )
                    self.table.setItem(row, column, item)
        finally:
            self.table.blockSignals(previous_state)

        self.refresh_graph()

    def on_material_checked(self, item):
        if item.column() != 0:
            return

        material_id = item.data(Qt.ItemDataRole.UserRole)
        if material_id is None:
            return

        if item.checkState() == Qt.CheckState.Checked:
            self.selected_material_ids.add(material_id)
        else:
            self.selected_material_ids.discard(material_id)

        # When a checkbox changes, show the hand-picked comparison.
        if self.graph_mode.currentText() != "Selected Materials":
            self.graph_mode.setCurrentText("Selected Materials")
        else:
            self.refresh_graph()

    def clear_comparison_selection(self, *args):
        self.selected_material_ids.clear()
        self.update_database()

    def get_comparison_materials(self):
        return [
            m for m in self.materials
            if m["id"] in self.selected_material_ids
        ]

    def refresh_graph(self, *args):
        selected = self.get_comparison_materials()
        names = ", ".join(m["name"] for m in selected[:4])
        if len(selected) > 4:
            names += f", +{len(selected) - 4} more"

        self.selection_count.setText(
            f"{len(selected)} materials selected for comparison"
            + (f": {names}" if names else "")
        )
        self.selection_count.setToolTip(
            "\n".join(m["name"] for m in selected)
        )
        self.clear_selection_button.setEnabled(bool(selected))

        selected_mode = self.graph_mode.currentText() == "Selected Materials"
        self.export_scope.setText(
            "Excel / CSV export: selected materials (including hidden selections)."
            if selected_mode else
            "Excel / CSV export: all materials matching the current filters."
        )

        self.export_excel_button.setToolTip(self.export_scope.text())
        self.export_csv_button.setToolTip(self.export_scope.text())
        self.draw_graph(selected if selected_mode else self.filtered_materials)
        if selected and selected_mode:
            try:
                from src.ui.scientific_bridge import on_material_completed
                on_material_completed(self)
            except Exception as exc:
                w=self.window()
                if hasattr(w,'statusBar'):w.statusBar().showMessage('Automatic material reporting failed: '+str(exc),12000)

    # ==========================================
    # Material comparison graph
    # ==========================================

    def draw_graph(self, materials):
        key = self.graph_property.currentData()
        label, unit, signed = COMPARISON_PROPERTIES[key]
        mode = self.graph_mode.currentText()
        logarithmic = self.graph_scale.currentText() == "Logarithmic"

        eligible = []
        missing = 0
        nonpositive = 0

        for material in materials:
            try:
                value = float(material.get(key))
            except (TypeError, ValueError, OverflowError):
                missing += 1
                continue

            if not math.isfinite(value) or (not signed and value <= 0):
                missing += 1
                continue

            if logarithmic and value <= 0:
                nonpositive += 1
                continue

            eligible.append((material, value))

        ordered = sorted(eligible, key=lambda pair: pair[1])

        if mode == "Top 20":
            ordered = ordered[-20:]
        elif mode == "Bottom 10":
            ordered = ordered[:10][::-1]
        elif mode == "Top 10":
            ordered = ordered[-10:]
        # Selected Materials: show all selected records with valid data.

        self.plotted_materials = [m for m, _ in ordered]
        self.export_graph_button.setEnabled(bool(ordered))
        self.graph_title.setText(f"{label} Comparison")

        scope = "selected" if mode == "Selected Materials" else "matching"
        summary = (
            f"{mode}: plotting {len(ordered)} of {len(materials)} "
            f"{scope} materials."
        )
        if missing:
            summary += f" {missing} unavailable or invalid values excluded."
        if nonpositive:
            summary += (
                f" {nonpositive} non-positive values excluded on log scale; "
                "choose Linear to include them."
            )
        self.graph_subtitle.setText(summary)

        # Allow longer selected lists to grow vertically without label overlap.
        height = max(420, 120 + 30 * len(ordered))
        self.canvas.setFixedHeight(height)

        self.figure.clear()
        self.figure.set_facecolor("#162033")
        ax = self.figure.add_subplot(111)
        ax.set_facecolor("#0E1521")
        if ordered:
            names = [m["name"] for m, _ in ordered]
            values = [value for _, value in ordered]
            # Use a positive baseline for logarithmic bars. Linear mode
            # retains the true zero baseline and supports signed expansion.
            if logarithmic:
                lower = min(values) / 2
                upper = max(values) * 2
                ax.set_xscale("log")
                bars = ax.barh(
                    names, [v - lower for v in values], left=lower,
                    color="#38BDF8", edgecolor="#7DD3FC", height=0.60
                )
                ax.set_xlim(lower, upper)
            else:
                bars = ax.barh(
                    names, values, color="#38BDF8",
                    edgecolor="#7DD3FC", height=0.60
                )
                lo, hi = min(0, min(values)), max(0, max(values))
                span = hi - lo
                if span == 0:
                    span = 1.0
                ax.set_xlim(
                    lo - (0.22 * span if lo < 0 else 0),
                    hi + 0.22 * span
                )
                if lo < 0:
                    ax.axvline(0, color="#64748B", linewidth=0.8)

            ax.bar_label(
                bars, labels=[f"{v:.5g}" for v in values],
                padding=5, color="#F1F5F9", fontsize=9
            )
            ax.margins(y=0.04)
        else:
            message = (
                "Tick material checkboxes above to build a comparison."
                if mode == "Selected Materials" and not materials else
                "No valid data for this property and scale."
            )
            ax.text(
                0.5, 0.5, message, transform=ax.transAxes,
                ha="center", va="center", color="#94A3B8", wrap=True
            )
            ax.set_yticks([])

        ax.set_title(f"{label} Comparison", color="#F1F5F9", pad=10)
        ax.set_xlabel(f"{label} ({unit})", color="#CBD5E1")
        ax.tick_params(axis="both", which="both", colors="#CBD5E1")
        ax.grid(axis="x", linestyle="--", alpha=0.15)
        ax.set_axisbelow(True)

        for spine in ax.spines.values():
            spine.set_color("#334155")

        self.figure.tight_layout()
        self.canvas.draw_idle()

    def on_material_name_clicked(self, row, column):
        if column != 0:
            return

        item = self.table.item(row, column)
        if item is None:
            return

        index = self.table.indexFromItem(item)
        option = QStyleOptionViewItem()
        option.initFrom(self.table.viewport())
        option.rect = self.table.visualRect(index)
        option.features = QStyleOptionViewItem.ViewItemFeature.HasCheckIndicator
        option.checkState = item.checkState()

        checkbox_rect = self.table.style().subElementRect(
            QStyle.SubElement.SE_ItemViewItemCheckIndicator,
            option,
            self.table
        )

        position = self.table.viewport().mapFromGlobal(QCursor.pos())

        if not option.rect.contains(position):
            return

        if checkbox_rect.adjusted(-4, -4, 4, 4).contains(position):
            return

        self.show_material_details(row, column)

    def show_material_details(self, row, column):

        item = self.table.item(row, 0)

        if item is None:
            return

        material_name = item.text()

        material = next(
            (
                m for m in self.materials
                if m["name"] == material_name
            ),
            None
        )

        if material is None:
            return

        dialog = MaterialDetailsDialog(
            material, self
        )

        dialog.exec()

    # Add a new custom material
    def add_material(self):

        categories = sorted({
            material["category"]
            for material in self.materials
        })

        dialog = MaterialEditorDialog(
            categories=categories,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            data = dialog.get_material_data()

            try:

                add_custom_material(data)

            except Exception as error:

                QMessageBox.warning(
                    self,
                    "Unable to Add Material",
                    str(error)
                )

                return

            self.refresh_material_database()

            QMessageBox.information(
                self,
                "Material Added Successfully",
                f"{data['name']} has been added "
                "to the ThermoForge Material Database."
            )

    # Retrieve selected material
    def get_selected_material(self):

        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self,
                "No Material Selected",
                "Please select a material from the table."
            )
            return None

        item = self.table.item(row, 0)

        if item is None:
            return None

        material_name = item.text()

        for material in self.materials:

            if material["name"] == material_name:
                return material

        return None

    # Edit an existing custom material
    def edit_material(self):

        material = self.get_selected_material()

        if material is None:
            return

        # Protect reference materials
        if material.get("is_custom") != 1:

            QMessageBox.warning(
                self,
                "Protected Reference Material",
                "Reference materials cannot be edited.\n\n"
                "Please create a custom material instead."
            )

            return

        categories = sorted({
            item["category"]
            for item in self.materials
        })

        dialog = MaterialEditorDialog(
            material=material,
            categories=categories,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            data = dialog.get_material_data()

            try:

                update_custom_material(
                    material["id"],
                    data
                )

            except Exception as error:

                QMessageBox.warning(
                    self,
                    "Unable to Update Material",
                    str(error)
                )

                return

            self.refresh_material_database()

            QMessageBox.information(
                self,
                "Material Updated Successfully",
                f"{data['name']} has been updated "
                "successfully."
            )

    # Delete an existing custom material
    def delete_material(self):

        material = self.get_selected_material()

        if material is None:
            return

        # Protect original reference materials
        if material.get("is_custom") != 1:

            QMessageBox.warning(
                self,
                "Protected Reference Material",
                "Reference materials cannot be deleted.\n\n"
                "Only custom materials can be removed."
            )

            return

        # Request confirmation before deletion
        confirmation = QMessageBox.question(
            self,
            "Confirm Material Deletion",
            f"Are you sure you want to delete "
            f"'{material['name']}'?\n\n"
            "This action is permanent and cannot be undone.",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        # Delete from SQLite database
        try:

            delete_custom_material(material["id"])

        except Exception as error:

            QMessageBox.warning(
                self,
                "Unable to Delete Material",
                str(error)
            )

            return

        # Refresh material database and remove deleted selections
        self.refresh_material_database()

        QMessageBox.information(
            self,
            "Material Deleted Successfully",
            f"{material['name']} has been permanently "
            "removed from the ThermoForge Material Database."
        )

    # Refresh database and category filters
    def refresh_material_database(self):

        current_category = (
            self.category.currentText()
        )

        # Reload all materials from SQLite
        self.materials = get_database_materials()
        self.selected_material_ids.intersection_update(
            m["id"] for m in self.materials
        )

        categories = sorted({
            material["category"]
            for material in self.materials
        })

        # Prevent unnecessary refresh events
        previous_state = (
            self.category.blockSignals(True)
        )

        try:

            self.category.clear()

            self.category.addItem(
                "All Categories"
            )

            self.category.addItems(
                categories
            )

            # Preserve existing category selection
            index = self.category.findText(
                current_category
            )

            if index >= 0:
                self.category.setCurrentIndex(index)
            else:
                self.category.setCurrentIndex(0)

        finally:

            self.category.blockSignals(
                previous_state
            )

        # Refresh table, counter and graph
        self.update_database()

    # Export selected materials in Selected Materials mode, otherwise
    # preserve the original filtered-database export behaviour.
    def get_export_materials(self):
        if self.graph_mode.currentText() == "Selected Materials":
            return self.get_comparison_materials()
        return list(self.filtered_materials)

    # Export material data to Excel
    def export_excel(self):

        materials = self.get_export_materials()

        if not materials:
            QMessageBox.warning(
                self,
                "No Materials Available",
                "There are no materials to export."
            )
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Material Database to Excel",
            str(
                Path.home() /
                ("ThermoForge_Comparison.xlsx"
                 if self.graph_mode.currentText() == "Selected Materials"
                 else "ThermoForge_Material_Database.xlsx")
            ),
            "Excel Workbook (*.xlsx)"
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".xlsx"):
            file_path += ".xlsx"

        try:

            export_materials_excel(
                materials,
                file_path
            )

            QMessageBox.information(
                self,
                "Excel Export Successful",
                f"{len(materials)} materials exported "
                f"successfully.\n\n"
                f"Saved to:\n{file_path}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Excel Export Failed",
                str(error)
            )

    # Export material data to CSV
    def export_csv(self):

        materials = self.get_export_materials()

        if not materials:
            QMessageBox.warning(
                self,
                "No Materials Available",
                "There are no materials to export."
            )
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Material Database to CSV",
            str(
                Path.home() /
                ("ThermoForge_Comparison.csv"
                 if self.graph_mode.currentText() == "Selected Materials"
                 else "ThermoForge_Material_Database.csv")
            ),
            "CSV Files (*.csv)"
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".csv"):
            file_path += ".csv"

        try:

            export_materials_csv(
                materials,
                file_path
            )

            QMessageBox.information(
                self,
                "CSV Export Successful",
                f"{len(materials)} materials exported "
                f"successfully.\n\n"
                f"Saved to:\n{file_path}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "CSV Export Failed",
                str(error)
            )



    # Export the current engineering graph
    def export_current_graph(self):

        if not self.plotted_materials:

            QMessageBox.warning(
                self,
                "No Graph Available",
                "Choose materials with valid values for "
                "the selected property and scale."
            )

            return

        figure = self.canvas.figure

        if not figure.axes:

            QMessageBox.warning(
                self,
                "No Graph Available",
                "Generate a graph before exporting."
            )

            return

        dialog = GraphExportDialog(
            figure=figure,
            default_name=(
                "ThermoForge_" + self.graph_property.currentData()
            ),
            parent=self
        )

        dialog.exec()
