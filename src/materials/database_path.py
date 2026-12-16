import os
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
SEED_DB = ROOT_DIR / "data" / "materials.db"

APP_DATA = Path(
    os.environ.get("LOCALAPPDATA", str(Path.home()))
) / "ThermoForge" / "data"

APP_DATA.mkdir(parents=True, exist_ok=True)

DB_PATH = APP_DATA / "materials.db"

if not DB_PATH.exists():
    shutil.copy2(SEED_DB, DB_PATH)