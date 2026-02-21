import base64
import hashlib
import hmac
import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional


DB_PATH = Path("data/tumorlab_users.db")


def _get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db():
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
        """
    )
    # Backward-compatible migrations for existing DBs
    cur.execute("PRAGMA table_info(users)")
    existing_cols = [r[1] for r in cur.fetchall()]
    if "role" not in existing_cols:
        cur.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS user_profiles (
            user_id INTEGER PRIMARY KEY,
            display_name TEXT,
            cancer_type_pref TEXT,
            initial_cells_pref INTEGER,
            duration_pref INTEGER,
            treatment_pref TEXT,
            mutations_pref TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token_hash TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            used INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """
    )
    conn.commit()
    conn.close()


def _hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)
    return base64.b64encode(salt).decode() + "$" + base64.b64encode(digest).decode()


def _verify_password(password: str, encoded: str) -> bool:
    try:
        salt_b64, digest_b64 = encoded.split("$", 1)
        salt = base64.b64decode(salt_b64.encode())
        expected = base64.b64decode(digest_b64.encode())
    except Exception:
        return False
    got = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)
    return hmac.compare_digest(got, expected)


def register_user(username: str, password: str, role: str = "user") -> Dict[str, str]:
    if not username or not password:
        return {"ok": "false", "message": "Username and password are required."}
    if len(password) < 6:
        return {"ok": "false", "message": "Password must be at least 6 characters."}
    role = (role or "user").strip().lower()
    if role not in {"user", "researcher", "admin"}:
        role = "user"
    if role == "admin":
        # Prevent arbitrary self-assigned admin accounts in prototype mode.
        role = "researcher"

    conn = _get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username.strip(), _hash_password(password), role),
        )
        conn.commit()
        return {"ok": "true", "message": f"Account created as role '{role}'. You can now log in."}
    except sqlite3.IntegrityError:
        return {"ok": "false", "message": "Username already exists."}
    finally:
        conn.close()


def authenticate_user(username: str, password: str) -> Optional[Dict]:
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, username, password_hash, role FROM users WHERE username = ?", (username.strip(),))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    if not _verify_password(password, row["password_hash"]):
        return None
    return {"id": int(row["id"]), "username": row["username"], "role": row["role"]}


def create_password_reset_token(username: str) -> Dict[str, str]:
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", ((username or "").strip(),))
    row = cur.fetchone()
    if not row:
        conn.close()
        return {"ok": "false", "message": "Username not found."}

    token_plain = base64.urlsafe_b64encode(os.urandom(12)).decode().rstrip("=")
    token_hash = hashlib.sha256(token_plain.encode("utf-8")).hexdigest()
    expires_at = (datetime.utcnow() + timedelta(minutes=20)).isoformat()
    cur.execute(
        "INSERT INTO password_reset_tokens (user_id, token_hash, expires_at, used) VALUES (?, ?, ?, 0)",
        (int(row["id"]), token_hash, expires_at),
    )
    conn.commit()
    conn.close()
    # Prototype flow: return token directly (no email backend)
    return {"ok": "true", "message": "Reset token generated (valid 20 min).", "token": token_plain}


def reset_password_with_token(username: str, token: str, new_password: str) -> Dict[str, str]:
    if not new_password or len(new_password) < 6:
        return {"ok": "false", "message": "New password must be at least 6 characters."}

    conn = _get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", ((username or "").strip(),))
    user = cur.fetchone()
    if not user:
        conn.close()
        return {"ok": "false", "message": "Username not found."}

    token_hash = hashlib.sha256((token or "").strip().encode("utf-8")).hexdigest()
    cur.execute(
        """
        SELECT id, expires_at, used FROM password_reset_tokens
        WHERE user_id = ? AND token_hash = ?
        ORDER BY id DESC LIMIT 1
        """,
        (int(user["id"]), token_hash),
    )
    row = cur.fetchone()
    if not row:
        conn.close()
        return {"ok": "false", "message": "Invalid reset token."}
    if int(row["used"]) == 1:
        conn.close()
        return {"ok": "false", "message": "Reset token already used."}
    if datetime.utcnow() > datetime.fromisoformat(str(row["expires_at"])):
        conn.close()
        return {"ok": "false", "message": "Reset token expired."}

    cur.execute("UPDATE users SET password_hash = ? WHERE id = ?", (_hash_password(new_password), int(user["id"])))
    cur.execute("UPDATE password_reset_tokens SET used = 1 WHERE id = ?", (int(row["id"]),))
    conn.commit()
    conn.close()
    return {"ok": "true", "message": "Password reset successful. You can now log in."}


def get_user_profile(user_id: int) -> Optional[Dict]:
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM user_profiles WHERE user_id = ?", (int(user_id),))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return dict(row)


def upsert_user_profile(
    user_id: int,
    display_name: str,
    cancer_type_pref: str,
    initial_cells_pref: int,
    duration_pref: int,
    treatment_pref: str,
    mutations_pref: str,
):
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO user_profiles
        (user_id, display_name, cancer_type_pref, initial_cells_pref, duration_pref, treatment_pref, mutations_pref)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            display_name=excluded.display_name,
            cancer_type_pref=excluded.cancer_type_pref,
            initial_cells_pref=excluded.initial_cells_pref,
            duration_pref=excluded.duration_pref,
            treatment_pref=excluded.treatment_pref,
            mutations_pref=excluded.mutations_pref
        """,
        (
            int(user_id),
            display_name or "",
            cancer_type_pref or "NSCLC",
            int(initial_cells_pref),
            int(duration_pref),
            treatment_pref or "combination_therapy",
            mutations_pref or "TP53,EGFR",
        ),
    )
    conn.commit()
    conn.close()
