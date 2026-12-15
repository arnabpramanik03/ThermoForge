
import csv

from pathlib import Path
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter


# Export column definitions
EXPORT_COLUMNS = [
    ("name", "Material Name"),
    ("category", "Category"),
    ("conductivity", "Conductivity (W/m·K)"),
    ("density", "Density (kg/m³)"),
    ("specific_heat", "Specific Heat (J/kg·K)"),
    ("thermal_diffusivity", "Diffusivity (m²/s)"),
    ("dynamic_viscosity", "Dynamic Viscosity (Pa·s)"),
    ("thermal_expansion", "Thermal Expansion (K⁻¹)"),
    ("melting_point", "Melting Point (K)"),
    ("reference_temperature", "Reference Temperature (K)"),
    ("material_grade", "Material Grade"),
    ("source", "Data Source"),
    ("notes", "Engineering Notes"),
    ("is_custom", "Material Type")
]


# Prepare individual export values
def get_export_value(material, key):

    if key == "is_custom":
        return (
            "Custom"
            if material.get(key) == 1
            else "Reference"
        )

    return material.get(key)


# Protect text against spreadsheet formula execution
def safe_text(value):

    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ):
            return "'" + value

    return value


# Export materials to Excel
def export_materials_excel(materials, file_path):

    materials = list(materials)

    if not materials:
        raise ValueError("No materials available to export.")

    file_path = Path(file_path)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Material Database"

    total_columns = len(EXPORT_COLUMNS)

    # Theme colours
    navy = "0E1521"
    cyan = "38BDF8"
    white = "FFFFFF"
    light_blue = "EAF4FB"
    dark_text = "1E293B"
    border_colour = "CBD5E1"

    # Main title
    sheet.merge_cells(
        start_row=1,
        start_column=1,
        end_row=1,
        end_column=total_columns
    )

    sheet["A1"] = "THERMOFORGE | MATERIAL DATABASE"

    sheet["A1"].font = Font(
        name="Calibri",
        size=22,
        bold=True,
        color=cyan
    )

    sheet["A1"].fill = PatternFill(
        "solid", fgColor=navy
    )

    sheet["A1"].alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    sheet.row_dimensions[1].height = 42

    # Subtitle
    sheet.merge_cells(
        start_row=2,
        start_column=1,
        end_row=2,
        end_column=total_columns
    )

    sheet["A2"] = "Engineering Analysis Studio"

    sheet["A2"].font = Font(
        size=13,
        italic=True,
        color="475569"
    )

    sheet["A2"].alignment = Alignment(
        horizontal="center"
    )

    # Export information
    sheet["A3"] = "Export Date"
    sheet["B3"] = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    sheet["A4"] = "Total Materials"
    sheet["B4"] = len(materials)

    sheet["A5"] = "Developed By"
    sheet["B5"] = "Arnab Pramanik"

    for row in range(3, 6):
        sheet.cell(row, 1).font = Font(
            bold=True,
            color=dark_text
        )

    # Column headers
    header_row = 7

    for column, (_, heading) in enumerate(
        EXPORT_COLUMNS, start=1
    ):

        cell = sheet.cell(
            header_row, column, heading
        )

        cell.fill = PatternFill(
            "solid", fgColor=navy
        )

        cell.font = Font(
            bold=True,
            color=white
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

    sheet.row_dimensions[header_row].height = 35

    # Material records
    for row_number, material in enumerate(
        materials, start=header_row + 1
    ):

        for column, (key, _) in enumerate(
            EXPORT_COLUMNS, start=1
        ):

            value = get_export_value(
                material, key
            )

            cell = sheet.cell(
                row_number,
                column,
                safe_text(value)
            )

            cell.font = Font(
                name="Calibri",
                size=11,
                color=dark_text
            )

            cell.fill = PatternFill(
                "solid",
                fgColor=(
                    light_blue
                    if row_number % 2 == 0
                    else white
                )
            )

            cell.border = Border(
                bottom=Side(
                    style="thin",
                    color=border_colour
                )
            )

            cell.alignment = Alignment(
                vertical="center",
                wrap_text=key in ("source", "notes")
            )

            # Scientific notation
            if key in [
                "thermal_diffusivity",
                "dynamic_viscosity",
                "thermal_expansion"
            ]:
                cell.number_format = "0.000000E+00"

            elif isinstance(value, (int, float)):
                cell.number_format = "0.00####"

        sheet.row_dimensions[row_number].height = 24

    # Column widths
    widths = [
        32, 25, 24, 20, 25, 24, 26,
        25, 22, 27, 22, 40, 50, 18
    ]

    for column, width in enumerate(
        widths, start=1
    ):

        sheet.column_dimensions[
            get_column_letter(column)
        ].width = width

    # Freeze header and material names
    sheet.freeze_panes = "B8"

    # Enable Excel filtering
    sheet.auto_filter.ref = (
        f"A{header_row}:"
        f"{get_column_letter(total_columns)}"
        f"{header_row + len(materials)}"
    )

    sheet.sheet_view.showGridLines = False

    # Information worksheet
    info = workbook.create_sheet("Export Information")

    information = [
        ["THERMOFORGE EXPORT INFORMATION", ""],
        ["Software", "ThermoForge"],
        ["Application", "Engineering Analysis Studio"],
        ["Developer", "Arnab Pramanik"],
        ["Total Materials", len(materials)],
        ["Unit System", "SI"],
        ["Missing Properties", "Blank cells"],
        ["Reference Materials", "Built-in database records"],
        ["Custom Materials", "User-defined records"],
        [
            "Disclaimer",
            "Material properties must be independently "
            "verified before engineering applications."
        ]
    ]

    for record in information:
        info.append(record)

    info.column_dimensions["A"].width = 35
    info.column_dimensions["B"].width = 85

    for cell in info[1]:
        cell.fill = PatternFill(
            "solid", fgColor=navy
        )
        cell.font = Font(
            bold=True,
            color=cyan,
            size=14
        )

    for row in info.iter_rows(min_row=2):
        row[0].font = Font(bold=True)
        row[1].alignment = Alignment(wrap_text=True)

    info.row_dimensions[10].height = 35
    info.sheet_view.showGridLines = False

    workbook.save(file_path)

    return str(file_path)


# Export materials to CSV
def export_materials_csv(materials, file_path):

    materials = list(materials)

    if not materials:
        raise ValueError("No materials available to export.")

    file_path = Path(file_path)

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            heading
            for _, heading in EXPORT_COLUMNS
        ])

        for material in materials:

            writer.writerow([
                safe_text(
                    get_export_value(material, key)
                )
                for key, _ in EXPORT_COLUMNS
            ])

    return str(file_path)


# Backend verification
if __name__ == "__main__":

    print("ThermoForge Material Export Engine")
    print("Excel export: Available")
    print("CSV export: Available")
    print("Export columns:", len(EXPORT_COLUMNS))
    print("Export backend loaded successfully.")
