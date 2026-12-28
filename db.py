"""حفظ دائم في Turso (libSQL) — نفس النمط المجرّب في بوت TON على Render.

إذا وُجد TURSO_AUTH_TOKEN تُحفظ البيانات في قاعدة Turso الخارجية ولا
تُمسح عند إعادة تشغيل HelM. بدون المفتاح يعمل بملف SQLite محلي
(للتجربة فقط). الأسرار من متغيرات البيئة فقط، لا شيء هنا.
"""
import json
import os
import sqlite3
import threading
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_DB = os.path.join(BASE_DIR, "mining_bot.db")
DEFAULT_TURSO_URL = "libsql://mining-bot-smailsmail22567-design.aws-eu-central-1.turso.io"

_lock = threading.Lock()
_conn = None
_using_turso = False


def _connect():
    global _conn, _using_turso
    if _conn is not None:
        return _conn
    url = os.environ.get("TURSO_DATABASE_URL", "").strip() or DEFAULT_TURSO_URL
    token = os.environ.get("TURSO_AUTH_TOKEN", "").strip()
    if url and token:
        import libsql  # يُثبَّت من requirements.txt على السيرفر
        conn = libsql.connect(LOCAL_DB, sync_url=url, auth_token=token, sync_interval=60)
        try:
            conn.sync()  # مزامنة مرة واحدة عند بدء التشغيل فقط
        except Exception:
            pass
        _using_turso = True
        _conn = conn
    else:
        _conn = sqlite3.connect(LOCAL_DB, check_same_thread=False)
        _using_turso = False
    _init_tables(_conn)
    return _conn


def using_turso():
    _connect()
    return _using_turso


def _init_tables(conn):
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "user_id INTEGER PRIMARY KEY, username TEXT DEFAULT '', "
        "state_json TEXT NOT NULL, updated_at INTEGER NOT NULL)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS settings ("
        "key TEXT PRIMARY KEY, value_json TEXT NOT NULL, updated_at INTEGER NOT NULL)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS withdrawals ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, "
        "amount REAL NOT NULL, address TEXT NOT NULL, "
        "status TEXT NOT NULL DEFAULT 'pending', created_at INTEGER NOT NULL)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS support_tickets ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, "
        "message TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open', "
        "created_at INTEGER NOT NULL)"
    )
    conn.commit()


def get_user_state(user_id):
    with _lock:
        cur = _connect().cursor()
        cur.execute("SELECT state_json FROM users WHERE user_id = ?", (int(user_id),))
        row = cur.fetchone()
    return json.loads(row[0]) if row else None


def save_user_state(user_id, username, state):
    with _lock:
        conn = _connect()
        conn.cursor().execute(
            "INSERT INTO users (user_id, username, state_json, updated_at) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET username = excluded.username, "
            "state_json = excluded.state_json, updated_at = excluded.updated_at",
            (int(user_id), username or "", json.dumps(state, ensure_ascii=False), int(time.time())),
        )
        conn.commit()


def list_users(limit=500):
    with _lock:
        cur = _connect().cursor()
        cur.execute(
            "SELECT user_id, username, state_json, updated_at FROM users "
            "ORDER BY updated_at DESC LIMIT ?", (int(limit),))
        rows = cur.fetchall()
    return [
        {"user_id": r[0], "username": r[1], "state": json.loads(r[2]), "updated_at": r[3]}
        for r in rows
    ]


def count_users():
    with _lock:
        cur = _connect().cursor()
        cur.execute("SELECT COUNT(*) FROM users")
        return int(cur.fetchone()[0])


def get_setting(key, default=None):
    with _lock:
        cur = _connect().cursor()
        cur.execute("SELECT value_json FROM settings WHERE key = ?", (key,))
        row = cur.fetchone()
    return json.loads(row[0]) if row else default


def save_setting(key, value):
    with _lock:
        conn = _connect()
        conn.cursor().execute(
            "INSERT INTO settings (key, value_json, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json, "
            "updated_at = excluded.updated_at",
            (key, json.dumps(value, ensure_ascii=False), int(time.time())),
        )
        conn.commit()


def add_withdrawal(user_id, amount, address):
    with _lock:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO withdrawals (user_id, amount, address, status, created_at) "
            "VALUES (?, ?, ?, 'pending', ?)",
            (int(user_id), float(amount), address, int(time.time())),
        )
        conn.commit()
        return cur.lastrowid


def list_withdrawals(limit=200):
    with _lock:
        cur = _connect().cursor()
        cur.execute(
            "SELECT id, user_id, amount, address, status, created_at FROM withdrawals "
            "ORDER BY id DESC LIMIT ?", (int(limit),))
        rows = cur.fetchall()
    return [
        {"id": r[0], "user_id": r[1], "amount": r[2], "address": r[3],
         "status": r[4], "created_at": r[5]}
        for r in rows
    ]


def get_withdrawal(withdrawal_id):
    with _lock:
        cur = _connect().cursor()
        cur.execute(
            "SELECT id, user_id, amount, address, status, created_at FROM withdrawals WHERE id = ?",
            (int(withdrawal_id),))
        r = cur.fetchone()
    if not r:
        return None
    return {"id": r[0], "user_id": r[1], "amount": r[2], "address": r[3],
            "status": r[4], "created_at": r[5]}


def set_withdrawal_status(withdrawal_id, status):
    with _lock:
        conn = _connect()
        conn.cursor().execute(
            "UPDATE withdrawals SET status = ? WHERE id = ?", (status, int(withdrawal_id)))
        conn.commit()


def delete_withdrawal(withdrawal_id):
    with _lock:
        conn = _connect()
        conn.cursor().execute("DELETE FROM withdrawals WHERE id = ?", (int(withdrawal_id),))
        conn.commit()


def add_ticket(user_id, message):
    with _lock:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO support_tickets (user_id, message, status, created_at) "
            "VALUES (?, ?, 'open', ?)",
            (int(user_id), message, int(time.time())),
        )
        conn.commit()
        return cur.lastrowid


def list_tickets(limit=200):
    with _lock:
        cur = _connect().cursor()
        cur.execute(
            "SELECT id, user_id, message, status, created_at FROM support_tickets "
            "ORDER BY id DESC LIMIT ?", (int(limit),))
        rows = cur.fetchall()
    return [
        {"id": r[0], "user_id": r[1], "message": r[2], "status": r[3], "created_at": r[4]}
        for r in rows
    ]


def set_ticket_status(ticket_id, status):
    with _lock:
        conn = _connect()
        conn.cursor().execute(
            "UPDATE support_tickets SET status = ? WHERE id = ?", (status, int(ticket_id)))
        conn.commit()
