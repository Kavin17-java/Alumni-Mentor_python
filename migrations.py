"""Transactional, repeatable upgrade from the original three-table database."""
from pathlib import Path
import sqlite3


def migrate(path):
    conn = sqlite3.connect(path, timeout=30)
    try:
        # Changing the role CHECK requires rebuilding users. Disable FK enforcement
        # only for this transaction; verify all references before committing.
        conn.execute('PRAGMA foreign_keys=OFF')
        conn.execute('BEGIN IMMEDIATE')
        exists = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='users'").fetchone()
        if exists:
            columns = {r[1] for r in conn.execute('PRAGMA table_info(users)')}
            if 'session_version' not in columns:
                conn.execute('''CREATE TABLE users_upgrade (
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('student','alumni','admin')),
                    active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),
                    created_at TEXT, department TEXT NOT NULL DEFAULT '', batch INTEGER,
                    session_version INTEGER NOT NULL DEFAULT 0)''')
                conn.execute('''INSERT INTO users_upgrade(id,name,email,password_hash,role)
                                SELECT id,name,email,password_hash,role FROM users''')
                conn.execute('DROP TABLE users')
                conn.execute('ALTER TABLE users_upgrade RENAME TO users')
            profile_columns = {r[1] for r in conn.execute('PRAGMA table_info(alumni_profiles)')}
            if profile_columns and 'details' not in profile_columns:
                conn.execute('''CREATE TABLE profiles_upgrade (
                    user_id INTEGER PRIMARY KEY REFERENCES users(id), industry TEXT NOT NULL DEFAULT '',
                    expertise TEXT NOT NULL DEFAULT '', job_role TEXT NOT NULL DEFAULT '', graduation_year INTEGER,
                    consent INTEGER NOT NULL DEFAULT 1 CHECK(consent IN (0,1)),
                    company TEXT NOT NULL DEFAULT '', department TEXT NOT NULL DEFAULT '',
                    details TEXT NOT NULL DEFAULT '{}')''')
                conn.execute('''INSERT INTO profiles_upgrade(user_id,industry,expertise,job_role,graduation_year,consent)
                    SELECT user_id,industry,expertise,job_role,graduation_year,consent FROM alumni_profiles''')
                # Preserve the old directory choice on upgrade, under admin control.
                conn.execute('UPDATE users SET active=0 WHERE id IN (SELECT user_id FROM alumni_profiles WHERE consent=0)')
                conn.execute('DROP TABLE alumni_profiles')
                conn.execute('ALTER TABLE profiles_upgrade RENAME TO alumni_profiles')
        schema = Path(__file__).with_name('schema.sql').read_text(encoding='utf-8')
        # executescript implicitly commits: execute statements individually instead.
        for statement in schema.split(';'):
            if statement.strip():
                conn.execute(statement)
        request_columns = {r[1] for r in conn.execute('PRAGMA table_info(mentorship_requests)')}
        for column in ('purpose', 'acceptance_message', 'shared_methods', 'shared_email',
                       'shared_whatsapp', 'shared_linkedin', 'rejection_reason', 'rejection_message', 'responded_at'):
            if column not in request_columns:
                definition = 'TEXT' if column == 'responded_at' else "TEXT NOT NULL DEFAULT ''"
                conn.execute(f'ALTER TABLE mentorship_requests ADD COLUMN {column} {definition}')
        if conn.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('Migration found invalid foreign keys; no changes were saved.')
        conn.execute('PRAGMA user_version=3')
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
