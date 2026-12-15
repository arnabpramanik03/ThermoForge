
import sqlite3
from pathlib import Path

from src.materials.material_database import get_materials
from src.materials.expanded_materials import get_material_catalogue
from src.materials.material_properties import get_material_properties

ROOT_DIR = Path(__file__).resolve().parents[2]
DB_PATH = ROOT_DIR / "data" / "materials.db"


def initialize_database():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                conductivity REAL,
                density REAL,
                specific_heat REAL,
                thermal_diffusivity REAL,
                dynamic_viscosity REAL,
                thermal_expansion REAL,
                melting_point REAL,
                reference_temperature REAL,
                material_grade TEXT,
                source TEXT,
                notes TEXT,
                is_custom INTEGER DEFAULT 0
            )
        """)

        for material in get_materials():

            k = material["conductivity"]
            rho = material["density"]
            cp = material["specific_heat"]

            alpha = k / (rho * cp) if rho > 0 and cp > 0 else None

            conn.execute("""
                INSERT OR IGNORE INTO materials (
                    name,
                    category,
                    conductivity,
                    density,
                    specific_heat,
                    thermal_diffusivity,
                    source,
                    notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                material["name"],
                material["category"],
                k,
                rho,
                cp,
                alpha,
                "Existing ThermoForge database",
                "Representative values; verification pending."
            ))
        for material in get_material_catalogue():

            conn.execute("""
                INSERT OR IGNORE INTO materials (
                    name,
                    category,
                    notes
                )
                VALUES (?, ?, ?)
            """, (
                material["name"],
                material["category"],
                "Material properties pending verification."
            ))
            for material in get_material_properties():

             conn.execute("""
                UPDATE materials
                SET conductivity = ?,
                    density = ?,
                    specific_heat = ?,
                    thermal_diffusivity = ?,
                    source = ?,
                    notes = ?
                WHERE name = ?
            """, (
                material["conductivity"],
                material["density"],
                material["specific_heat"],
                material["thermal_diffusivity"],
                "Preliminary engineering dataset",
                "Representative values; verification pending.",
                material["name"]
            ))
        count = conn.execute(
            "SELECT COUNT(*) FROM materials"
        ).fetchone()[0]

    print("Database initialized successfully.")
    print(f"Database location: {DB_PATH}")
    print(f"Total materials: {count}")


if __name__ == "__main__":
    initialize_database()
