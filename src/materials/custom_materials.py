
import sqlite3
import math

from pathlib import Path
from contextlib import closing


DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "materials.db"
)


# Calculate thermal diffusivity
def calculate_diffusivity(
    conductivity, density, specific_heat
):
    return conductivity / (density * specific_heat)


# Validate material properties
def validate_material(material):

    name = str(material.get("name") or "").strip()
    category = str(material.get("category") or "").strip()

    if not name:
        raise ValueError("Material name is required.")

    if not category:
        raise ValueError("Material category is required.")

    required_properties = [
        "conductivity",
        "density",
        "specific_heat"
    ]

    for key in required_properties:

        try:
            value = float(material[key])
        except (KeyError, ValueError, TypeError):
            raise ValueError(
                f"Invalid value for {key}."
            )

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{key} must be a positive finite number."
            )

    return True


# Check for duplicate material names
def material_exists(name, exclude_id=None):

    with closing(sqlite3.connect(DB_PATH)) as conn:

        query = """
            SELECT id
            FROM materials
            WHERE LOWER(TRIM(name)) = LOWER(TRIM(?))
        """

        parameters = [name]

        if exclude_id is not None:
            query += " AND id != ?"
            parameters.append(exclude_id)

        result = conn.execute(
            query, parameters
        ).fetchone()

        return result is not None


# Prepare material properties
def prepare_material(material):

    validate_material(material)

    conductivity = float(material["conductivity"])
    density = float(material["density"])
    specific_heat = float(material["specific_heat"])

    diffusivity = calculate_diffusivity(
        conductivity,
        density,
        specific_heat
    )

    if not math.isfinite(diffusivity) or diffusivity <= 0:
        raise ValueError("Invalid thermal diffusivity.")

    optional_values = []

    for key in [
        "dynamic_viscosity",
        "thermal_expansion",
        "melting_point",
        "reference_temperature"
    ]:

        value = material.get(key)

        if value is None or value == "":
            optional_values.append(None)
            continue

        value = float(value)

        if not math.isfinite(value):
            raise ValueError(f"Invalid value for {key}.")

        if key != "thermal_expansion" and value <= 0:
            raise ValueError(f"{key} must be positive.")

        optional_values.append(value)

    return (
        material["name"].strip(),
        material["category"].strip(),
        conductivity,
        density,
        specific_heat,
        diffusivity,
        *optional_values,
        material.get("material_grade"),
        material.get("source") or "User-defined material",
        material.get("notes")
    )


# Add a custom material
def add_custom_material(material):

    values = prepare_material(material)

    if material_exists(values[0]):
        raise ValueError(
            "A material with this name already exists."
        )

    with closing(sqlite3.connect(DB_PATH)) as conn:

        with conn:

            cursor = conn.execute("""
                INSERT INTO materials (
                    name,
                    category,
                    conductivity,
                    density,
                    specific_heat,
                    thermal_diffusivity,
                    dynamic_viscosity,
                    thermal_expansion,
                    melting_point,
                    reference_temperature,
                    material_grade,
                    source,
                    notes,
                    is_custom
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, 1
                )
            """, values)

            return cursor.lastrowid


# Update an existing custom material
def update_custom_material(material_id, material):

    values = prepare_material(material)

    if material_exists(
        values[0],
        exclude_id=material_id
    ):
        raise ValueError(
            "A material with this name already exists."
        )

    with closing(sqlite3.connect(DB_PATH)) as conn:

        with conn:

            cursor = conn.execute("""
                UPDATE materials
                SET
                    name = ?,
                    category = ?,
                    conductivity = ?,
                    density = ?,
                    specific_heat = ?,
                    thermal_diffusivity = ?,
                    dynamic_viscosity = ?,
                    thermal_expansion = ?,
                    melting_point = ?,
                    reference_temperature = ?,
                    material_grade = ?,
                    source = ?,
                    notes = ?
                WHERE id = ?
                AND is_custom = 1
            """, values + (material_id,))

            if cursor.rowcount == 0:
                raise ValueError(
                    "Reference materials cannot be edited, "
                    "or the material does not exist."
                )

    return True


# Delete a custom material
def delete_custom_material(material_id):

    with closing(sqlite3.connect(DB_PATH)) as conn:

        with conn:

            cursor = conn.execute("""
                DELETE FROM materials
                WHERE id = ?
                AND is_custom = 1
            """, (material_id,))

            if cursor.rowcount == 0:
                raise ValueError(
                    "Reference materials cannot be deleted, "
                    "or the material does not exist."
                )

    return True


# Retrieve custom materials
def get_custom_materials():

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.row_factory = sqlite3.Row

        records = conn.execute("""
            SELECT *
            FROM materials
            WHERE is_custom = 1
            ORDER BY name
        """).fetchall()

        return [dict(row) for row in records]


# Backend verification
if __name__ == "__main__":

    if not DB_PATH.is_file():
        raise FileNotFoundError(DB_PATH)

    print("Custom Material Backend loaded successfully.")
    print("Database:", DB_PATH)
    print("Custom materials:", len(get_custom_materials()))
    print("Reference material protection enabled.")
