
import math

from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout,
    QHBoxLayout, QFormLayout, QLabel,
    QLineEdit, QComboBox, QTextEdit,
    QPushButton, QScrollArea, QFrame,
    QMessageBox
)

from src.materials.custom_materials import (
    validate_material,
    prepare_material,
    calculate_diffusivity
)


class MaterialEditorDialog(QDialog):

    def __init__(
        self, material=None,
        categories=None, parent=None
    ):
        super().__init__(parent)

        self.material = material or {}
        self.edit_mode = material is not None
        self.result_data = None
        self.fields = {}

        self.setWindowTitle(
            "ThermoForge | Material Management"
        )

        self.resize(780, 800)
        self.setMinimumSize(600, 500)

        self.setStyleSheet("""
            QDialog, QWidget {
                background-color: #0E1521;
                color: #F1F5F9;
            }

            QLineEdit, QComboBox, QTextEdit {
                background-color: #162033;
                color: #F1F5F9;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 8px;
            }

            QLineEdit:focus,
            QComboBox:focus,
            QTextEdit:focus {
                border: 1px solid #38BDF8;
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
        main_layout.setContentsMargins(
            24, 24, 24, 24
        )

        # Scrollable form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(18)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        # Dialog heading
        title = QLabel(
            "Edit Custom Material"
            if self.edit_mode
            else "Add Custom Material"
        )

        title.setStyleSheet(
            "font-size: 28px;"
            "font-weight: bold;"
            "color: #38BDF8;"
        )

        layout.addWidget(title)

        subtitle = QLabel(
            "Define your own engineering "
            "material properties."
        )

        subtitle.setStyleSheet(
            "color: #94A3B8;"
        )
        subtitle.setWordWrap(True)

        layout.addWidget(subtitle)

        # Basic information
        layout.addWidget(
            self.create_heading(
                "Basic Information"
            )
        )

        basic_form = QFormLayout()
        basic_form.setSpacing(12)

        self.add_field(
            basic_form,
            "Material Name *",
            "name",
            "Enter material name"
        )

        self.category = QComboBox()
        self.category.setEditable(True)
        self.category.setMinimumHeight(38)

        default_categories = [
            "Metal",
            "Ceramic",
            "Polymer",
            "Semiconductor",
            "Composite",
            "Insulation",
            "Liquid",
            "Gas",
            "PCM",
            "Building Material"
        ]

        available_categories = (
            categories or default_categories
        )

        self.category.addItems(
            sorted(set(available_categories))
        )

        if self.material.get("category"):
            self.category.setCurrentText(
                self.material["category"]
            )

        basic_form.addRow(
            "Category *",
            self.category
        )

        layout.addLayout(basic_form)

        # Primary thermal properties
        layout.addWidget(
            self.create_heading(
                "Primary Thermal Properties"
            )
        )

        primary_form = QFormLayout()
        primary_form.setSpacing(12)

        self.add_field(
            primary_form,
            "Conductivity (W/m\u00b7K) *",
            "conductivity",
            "Positive numerical value"
        )

        self.add_field(
            primary_form,
            "Density (kg/m\u00b3) *",
            "density",
            "Positive numerical value"
        )

        self.add_field(
            primary_form,
            "Specific Heat (J/kg\u00b7K) *",
            "specific_heat",
            "Positive numerical value"
        )

        self.diffusivity = QLineEdit()
        self.diffusivity.setReadOnly(True)

        self.diffusivity.setPlaceholderText(
            "Automatically calculated"
        )

        self.diffusivity.setStyleSheet(
            "color: #38BDF8;"
            "font-weight: bold;"
        )

        primary_form.addRow(
            "Diffusivity (m\u00b2/s)",
            self.diffusivity
        )

        layout.addLayout(primary_form)

        # Additional properties
        layout.addWidget(
            self.create_heading(
                "Additional Engineering Properties"
            )
        )

        advanced_form = QFormLayout()
        advanced_form.setSpacing(12)

        advanced_fields = [
            (
                "Dynamic Viscosity (Pa\u00b7s)",
                "dynamic_viscosity"
            ),
            (
                "Thermal Expansion (K\u207b\u00b9)",
                "thermal_expansion"
            ),
            (
                "Melting Point (K)",
                "melting_point"
            ),
            (
                "Reference Temperature (K)",
                "reference_temperature"
            ),
            (
                "Material Grade",
                "material_grade"
            ),
            (
                "Data Source",
                "source"
            )
        ]

        for label, key in advanced_fields:

            self.add_field(
                advanced_form,
                label,
                key,
                "Optional"
            )

        layout.addLayout(advanced_form)

        # Engineering notes
        layout.addWidget(
            self.create_heading(
                "Engineering Notes"
            )
        )

        self.notes = QTextEdit()

        self.notes.setPlaceholderText(
            "Enter additional material information..."
        )

        self.notes.setPlainText(
            self.material.get("notes") or ""
        )

        self.notes.setFixedHeight(100)

        layout.addWidget(self.notes)

        # Engineering notice
        notice = QLabel(
            "* Required fields. Enter all properties "
            "in the specified SI units. User-defined "
            "properties must be independently verified."
        )

        notice.setWordWrap(True)
        notice.setStyleSheet(
            "color: #FBBF24;"
        )

        layout.addWidget(notice)
        layout.addStretch()

        # Dialog buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)

        save_button = QPushButton(
            "Update Material"
            if self.edit_mode
            else "Save Material"
        )

        save_button.clicked.connect(
            self.save_material
        )

        button_layout.addWidget(cancel_button)
        button_layout.addWidget(save_button)

        main_layout.addLayout(button_layout)

        # Live diffusivity calculation
        for key in [
            "conductivity",
            "density",
            "specific_heat"
        ]:

            self.fields[key].textChanged.connect(
                self.update_diffusivity
            )

        self.update_diffusivity()

    # Create section heading
    def create_heading(self, text):

        label = QLabel(text)

        label.setStyleSheet(
            "font-size: 18px;"
            "font-weight: bold;"
            "color: #F1F5F9;"
        )

        return label

    # Create input field
    def add_field(
        self, form, label, key, placeholder
    ):

        field = QLineEdit()
        field.setMinimumHeight(38)
        field.setPlaceholderText(placeholder)

        value = self.material.get(key)

        if value is not None:
            field.setText(str(value))

        self.fields[key] = field

        form.addRow(label, field)

    # Automatically calculate diffusivity
    def update_diffusivity(self, *args):

        try:

            k = float(
                self.fields["conductivity"].text()
            )

            rho = float(
                self.fields["density"].text()
            )

            cp = float(
                self.fields["specific_heat"].text()
            )

            if not all(
                math.isfinite(v) and v > 0
                for v in (k, rho, cp)
            ):
                self.diffusivity.clear()
                return

            alpha = calculate_diffusivity(
                k, rho, cp
            )

            if not math.isfinite(alpha) or alpha <= 0:
                self.diffusivity.clear()
                return

            self.diffusivity.setText(
                f"{alpha:.6e}"
            )

        except (
            ValueError,
            ZeroDivisionError,
            OverflowError
        ):

            self.diffusivity.clear()

    # Validate and return material data
    def save_material(self):

        data = {
            key: field.text().strip()
            for key, field in self.fields.items()
        }

        data["category"] = (
            self.category.currentText().strip()
        )

        data["notes"] = (
            self.notes.toPlainText().strip()
        )

        try:

            validate_material(data)
            prepare_material(data)

        except (
            ValueError,
            TypeError,
            OverflowError,
            ZeroDivisionError
        ) as error:

            QMessageBox.warning(
                self,
                "Invalid Material Properties",
                str(error)
            )

            return

        self.result_data = data
        self.accept()

    # Return validated form data
    def get_material_data(self):

        return self.result_data
