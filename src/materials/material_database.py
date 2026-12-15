# ThermoForge - Engineering Material Database
# Material properties in SI units

MATERIALS = [
    # Name, Category, Conductivity, Density, Specific Heat
    ("Aluminium", "Metal", 237, 2700, 897),
    ("Copper", "Metal", 401, 8960, 385),
    ("Silver", "Metal", 429, 10490, 235),
    ("Gold", "Metal", 317, 19300, 129),
    ("Stainless Steel", "Metal", 16.2, 8000, 500),
    ("Titanium", "Metal", 21.9, 4500, 523),
    ("Brass", "Metal", 109, 8500, 380),
    ("Silicon", "Semiconductor", 148, 2330, 700),
    ("Glass", "Ceramic", 1.0, 2500, 840),
    ("Alumina", "Ceramic", 30, 3900, 880),
    ("Water", "Liquid", 0.60, 997, 4182),
    ("Air", "Gas", 0.026, 1.225, 1005),
]


def get_materials():
    return [
        {
            "name": name,
            "category": category,
            "conductivity": k,
            "density": rho,
            "specific_heat": cp,
        }
        for name, category, k, rho, cp in MATERIALS
    ]

# ==========================================
# ThermoForge SQLite Database Backend V2.0
# ==========================================

import sqlite3
from pathlib import Path


DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "materials.db"
)


def get_database_materials():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Material database not found: {DB_PATH}"
        )

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        records = conn.execute("""
            SELECT *
            FROM materials
            ORDER BY category, name
        """).fetchall()

        return [dict(row) for row in records]
