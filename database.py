# =============================================================================
# database.py — Singing Bowl Outreach CRM
# SQLite CRUD operations for leads
# =============================================================================

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "leads.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Creates the leads table (and migrates missing columns)."""
    conn   = get_connection()
    cursor = conn.cursor()

    # Create table if not exists (includes website column)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            company    TEXT    NOT NULL,
            email      TEXT    NOT NULL,
            platform   TEXT    DEFAULT 'Other',
            status     TEXT    DEFAULT 'New',
            website    TEXT    DEFAULT '',
            created_at TEXT    DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migrate: add website column if it doesn't exist yet (handles old DBs)
    try:
        cursor.execute("ALTER TABLE leads ADD COLUMN website TEXT DEFAULT ''")
        print("[DB] Migrated: added 'website' column.")
    except Exception:
        pass   # Column already exists — that's fine

    conn.commit()
    conn.close()
    print("[DB] Database ready.")


def get_all_leads():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leads ORDER BY id DESC")
    leads  = cursor.fetchall()
    conn.close()
    return leads


def get_lead_by_id(lead_id):
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
    lead   = cursor.fetchone()
    conn.close()
    return lead


def add_lead(company, email, platform, status, website=""):
    conn       = get_connection()
    cursor     = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO leads (company, email, platform, status, website, created_at) VALUES (?,?,?,?,?,?)",
        (company, email, platform, status, website, created_at),
    )
    conn.commit()
    conn.close()


def delete_lead(lead_id):
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    conn.commit()
    conn.close()


def get_stats():
    conn   = get_connection()
    cursor = conn.cursor()

    def count(where=""):
        cursor.execute(f"SELECT COUNT(*) as c FROM leads {where}")
        return cursor.fetchone()["c"]

    stats = {
        "total":     count(),
        "new":       count("WHERE status='New'"),
        "contacted": count("WHERE status='Contacted'"),
        "replied":   count("WHERE status='Replied'"),
        "closed":    count("WHERE status='Closed'"),
        "this_week": count("WHERE created_at >= datetime('now','-7 days')"),
    }
    conn.close()
    return stats
