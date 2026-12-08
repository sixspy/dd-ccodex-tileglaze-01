"""SQLite 引导 · 瓷砖施釉窑台。"""
from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DB_PATH = DATA / "tileglaze.db"
FIXTURES = ROOT / "fixtures" / "seed.json"

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        display_name TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS glaze_runs (
        id INTEGER PRIMARY KEY,
        run_no TEXT UNIQUE NOT NULL,
        car_no TEXT,
        glaze_code TEXT,
        viscosity_cp REAL,
        wet_g REAL,
        reclaim_g REAL,
        status TEXT NOT NULL DEFAULT 'draft',
        trial_flag INTEGER DEFAULT 0,
        spray_booth TEXT,
        kiln_zone TEXT,
        note TEXT,
        created_at TEXT,
        updated_at TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS kiln_cars (
        id INTEGER PRIMARY KEY,
        car_no TEXT UNIQUE NOT NULL,
        cleaned INTEGER DEFAULT 0,
        pressure_ok INTEGER DEFAULT 1,
        last_run_id INTEGER,
        load_status TEXT DEFAULT 'idle',
        sweep_note TEXT,
        updated_at TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS spray_booths (
        id INTEGER PRIMARY KEY,
        booth_code TEXT UNIQUE NOT NULL,
        gun_centered INTEGER DEFAULT 0,
        holder TEXT,
        formal INTEGER DEFAULT 0,
        last_token TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS delta_e_samples (
        id INTEGER PRIMARY KEY,
        sample_no TEXT UNIQUE NOT NULL,
        run_id INTEGER,
        returned INTEGER DEFAULT 0,
        de_value REAL,
        prefill_blocked INTEGER DEFAULT 1,
        stamped INTEGER DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS recipe_points (
        id INTEGER PRIMARY KEY,
        car_id INTEGER NOT NULL,
        glaze_pt TEXT NOT NULL,
        sealed INTEGER DEFAULT 0,
        line_code TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS reclaim_batches (
        id INTEGER PRIMARY KEY,
        batch_no TEXT UNIQUE NOT NULL,
        run_id INTEGER,
        reclaim_g REAL,
        wet_g REAL,
        aligned INTEGER DEFAULT 0,
        pail_no TEXT,
        line_code TEXT,
        status TEXT DEFAULT 'open'
    )""",
    """CREATE TABLE IF NOT EXISTS align_pairs (
        id INTEGER PRIMARY KEY,
        run_id INTEGER,
        wet_g REAL,
        reclaim_g REAL,
        aligned INTEGER DEFAULT 0,
        written_at TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS mutex_marks (
        id INTEGER PRIMARY KEY,
        lock_name TEXT,
        winner TEXT,
        loser TEXT,
        created_at TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS shadow_bins (
        id INTEGER PRIMARY KEY,
        kind TEXT,
        payload TEXT,
        promoted INTEGER DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS stamp_rows (
        id INTEGER PRIMARY KEY,
        run_id INTEGER,
        viscosity_ok INTEGER DEFAULT 0,
        delta_ok INTEGER DEFAULT 0,
        stamped INTEGER DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS run_events (
        id INTEGER PRIMARY KEY,
        run_id INTEGER,
        event_type TEXT,
        detail TEXT,
        created_at TEXT
    )""",
    "CREATE INDEX IF NOT EXISTS idx_runs_status ON glaze_runs(status)",
    "CREATE INDEX IF NOT EXISTS idx_runs_car ON glaze_runs(car_no)",
    "CREATE INDEX IF NOT EXISTS idx_runs_no ON glaze_runs(run_no)",
]


def connect() -> sqlite3.Connection:
    DATA.mkdir(parents=True, exist_ok=True)
    # isolation_level=None：关闭 Python 层隐式事务，改由代码显式
    # BEGIN IMMEDIATE / COMMIT 控制，保证并发抢占的原子性
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn


_write_local = threading.local()


def write_connect() -> sqlite3.Connection:
    """供写事务使用的线程局部独立连接（与只读请求连接分离）。

    每个线程一条写连接，并发请求各自 BEGIN IMMEDIATE，由 SQLite 文件锁
    在连接间仲裁，避免多线程在同一连接上嵌套/串扰事务。
    缓存按 DB_PATH 校验：库路径变更（如测试换临时库）即重连。
    """
    conn = getattr(_write_local, "conn", None)
    conn_path = getattr(_write_local, "path", None)
    if conn is None or conn_path != str(DB_PATH):
        if conn is not None:
            conn.close()
        conn = connect()
        _write_local.conn = conn
        _write_local.path = str(DB_PATH)
    return conn


def reset_write_conn() -> None:
    conn = getattr(_write_local, "conn", None)
    if conn is not None:
        conn.close()
    _write_local.conn = None
    _write_local.path = None


def bootstrap() -> sqlite3.Connection:
    conn = connect()
    for sql in SCHEMA:
        conn.execute(sql)
    conn.commit()
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        seed(conn)
    return conn


def seed(conn: sqlite3.Connection) -> None:
    raw = json.loads(FIXTURES.read_text(encoding="utf-8"))
    for u in raw.get("users", []):
        conn.execute(
            "INSERT OR IGNORE INTO users(username, password, role, display_name) VALUES (?,?,?,?)",
            (u["username"], u["password"], u["role"], u.get("display_name", u["username"])),
        )
    for row in raw.get("rows", []):
        table = row["table"]
        data = row["data"]
        cols = ",".join(data.keys())
        ph = ",".join("?" for _ in data)
        conn.execute(
            f"INSERT OR IGNORE INTO {table} ({cols}) VALUES ({ph})",
            list(data.values()),
        )
    conn.commit()


def table_counts(conn: sqlite3.Connection) -> dict[str, int]:
    out: dict[str, int] = {}
    cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    for (name,) in cur.fetchall():
        if name.startswith("sqlite_"):
            continue
        n = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        out[name] = n
    return out
