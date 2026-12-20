from pathlib import Path
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_PATH = DATABASE_DIR / "parfume.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection and enable foreign-key validation."""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create all tables and insert the default product categories once."""
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection() as connection:
        connection.executescript(schema)
        default_categories = [
            ("عطور مركزة", "عطور يتم تركيبها أو تعبئتها داخل المحل"),
            ("عطور جاهزة", "عطور جاهزة ومعبأة في قوارير"),
            ("هدايا", "علب ومجموعات الهدايا"),
            ("إكسسوارات", "الإكسسوارات ومستلزمات الزينة"),
        ]
        connection.executemany(
            "INSERT OR IGNORE INTO categories (category_name, description) VALUES (?, ?)",
            default_categories,
        )
