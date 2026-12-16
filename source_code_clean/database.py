import sqlite3
from pathlib import Path
from datetime import datetime, date
import hashlib
import hmac
import secrets

DB_PATH = Path(__file__).parent / "data" / "posyandu.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password: str, salt: bytes | None = None) -> str:
    """PBKDF2 password hash; never store plain-text passwords."""
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return f"{salt.hex()}:{digest.hex()}"

def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split(":")
        actual = hash_password(password, bytes.fromhex(salt_hex)).split(":")[1]
        return hmac.compare_digest(actual, digest_hex)
    except (ValueError, TypeError):
        return False

def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('kader', 'orang_tua')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS children (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_user_id INTEGER NOT NULL,
            full_name TEXT NOT NULL,
            birth_date TEXT NOT NULL,
            sex TEXT NOT NULL CHECK(sex IN ('L', 'P')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(parent_user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            measured_on TEXT NOT NULL,
            weight_kg REAL NOT NULL CHECK(weight_kg > 0 AND weight_kg < 100),
            height_cm REAL NOT NULL CHECK(height_cm > 0 AND height_cm < 200),
            measurement_position TEXT NOT NULL CHECK(
                measurement_position IN ('berdiri', 'terlentang')
            ),
            head_circumference_cm REAL,
            notes TEXT,
            recorded_by INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(child_id) REFERENCES children(id),
            FOREIGN KEY(recorded_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER NOT NULL,
            visit_date TEXT NOT NULL,
            notes TEXT,
            recorded_by INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(child_id) REFERENCES children(id),
            FOREIGN KEY(recorded_by) REFERENCES users(id)
        );

        CREATE INDEX IF NOT EXISTS idx_children_parent ON children(parent_user_id);
        CREATE INDEX IF NOT EXISTS idx_measurements_child_date
            ON measurements(child_id, measured_on);
        CREATE INDEX IF NOT EXISTS idx_visits_child_date
            ON visits(child_id, visit_date);
        """)

def create_user(full_name, username, password, role):
    if role not in ("kader", "orang_tua"):
        raise ValueError("Peran pengguna tidak valid.")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO users(full_name, username, password_hash, role) VALUES (?, ?, ?, ?)",
            (full_name.strip(), username.strip().lower(), hash_password(password), role)
        )

def authenticate(username, password):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username=? AND is_active=1",
            (username.strip().lower(),)
        ).fetchone()
    if row and verify_password(password, row["password_hash"]):
        return dict(row)
    return None

def create_child(parent_user_id, full_name, birth_date, sex):
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO children(parent_user_id, full_name, birth_date, sex) VALUES (?, ?, ?, ?)",
            (parent_user_id, full_name.strip(), birth_date.isoformat(), sex)
        )
        return cur.lastrowid

def list_children(user):
    with get_connection() as conn:
        if user["role"] == "kader":
            rows = conn.execute(
                """SELECT c.*, u.full_name AS parent_name
                   FROM children c JOIN users u ON u.id=c.parent_user_id
                   ORDER BY c.full_name"""
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM children WHERE parent_user_id=? ORDER BY full_name",
                (user["id"],)
            ).fetchall()
    return [dict(r) for r in rows]

def add_measurement(child_id, measured_on, weight_kg, height_cm,
                    measurement_position, head_circumference_cm, notes, recorded_by):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO measurements
            (child_id, measured_on, weight_kg, height_cm, measurement_position,
             head_circumference_cm, notes, recorded_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (child_id, measured_on.isoformat(), weight_kg, height_cm,
             measurement_position, head_circumference_cm, notes, recorded_by)
        )

def list_measurements(child_id):
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT * FROM measurements WHERE child_id=?
               ORDER BY measured_on""", (child_id,)
        ).fetchall()
    return [dict(r) for r in rows]

def add_visit(child_id, visit_date, notes, recorded_by):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO visits(child_id, visit_date, notes, recorded_by) VALUES (?, ?, ?, ?)",
            (child_id, visit_date.isoformat(), notes, recorded_by)
        )

def list_visits(child_id):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM visits WHERE child_id=? ORDER BY visit_date DESC",
            (child_id,)
        ).fetchall()
    return [dict(r) for r in rows]
