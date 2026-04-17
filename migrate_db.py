"""
Database Migration Script
Safely adds new columns to existing tables without losing data.
Run once: python migrate_db.py
"""
import sqlite3

conn = sqlite3.connect("jobs.db")
cur = conn.cursor()

# ── user_profiles: new columns ────────────────────────────────────────────────
cur.execute("PRAGMA table_info(user_profiles)")
up_cols = [r[1] for r in cur.fetchall()]
print("user_profiles existing columns:", up_cols)

new_up_cols = {
    "experience_years": "INTEGER DEFAULT 0",
    "preferred_queries": "TEXT DEFAULT ''",
}
for col, definition in new_up_cols.items():
    if col not in up_cols:
        cur.execute(f"ALTER TABLE user_profiles ADD COLUMN {col} {definition}")
        print(f"  ✅ Added user_profiles.{col}")
    else:
        print(f"  ⏭  user_profiles.{col} already exists")

# ── jobs: new columns ─────────────────────────────────────────────────────────
cur.execute("PRAGMA table_info(jobs)")
job_cols = [r[1] for r in cur.fetchall()]
print("\njobs existing columns:", job_cols)

new_job_cols = {
    "skill_score":       "REAL DEFAULT 0.0",
    "role_score":        "REAL DEFAULT 0.0",
    "experience_score":  "REAL DEFAULT 0.0",
    "location_score":    "REAL DEFAULT 0.0",
    "apply_link":        "TEXT DEFAULT ''",
}
for col, definition in new_job_cols.items():
    if col not in job_cols:
        cur.execute(f"ALTER TABLE jobs ADD COLUMN {col} {definition}")
        print(f"  ✅ Added jobs.{col}")
    else:
        print(f"  ⏭  jobs.{col} already exists")

conn.commit()

# ── New tables ────────────────────────────────────────────────────────────────
print("\nCreating new tables if they don't exist...")

cur.execute("""
CREATE TABLE IF NOT EXISTS user_activity (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id      TEXT,
    action      TEXT,
    job_title   TEXT,
    job_skills  TEXT,
    match_score REAL,
    timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
print("  ✅ user_activity table ready")

cur.execute("""
CREATE TABLE IF NOT EXISTS skill_gaps (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    skill         TEXT UNIQUE,
    missing_count INTEGER DEFAULT 0,
    demand_count  INTEGER DEFAULT 0,
    last_seen     DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
print("  ✅ skill_gaps table ready")

cur.execute("""
CREATE TABLE IF NOT EXISTS notifications (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    message     TEXT,
    notif_type  TEXT,
    job_id      TEXT,
    is_read     INTEGER DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
print("  ✅ notifications table ready")

conn.commit()
conn.close()
print("\n🎉 Migration complete! You can now run: streamlit run app.py")
