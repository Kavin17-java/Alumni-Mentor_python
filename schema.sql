CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
 password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('student','alumni','admin')),
 active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),
 created_at TEXT DEFAULT CURRENT_TIMESTAMP, department TEXT NOT NULL DEFAULT '', batch INTEGER,
 session_version INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS alumni_profiles (
 user_id INTEGER PRIMARY KEY REFERENCES users(id), industry TEXT NOT NULL DEFAULT '',
 expertise TEXT NOT NULL DEFAULT '', job_role TEXT NOT NULL DEFAULT '', graduation_year INTEGER,
 consent INTEGER NOT NULL DEFAULT 1 CHECK(consent IN (0,1)),
 company TEXT NOT NULL DEFAULT '', department TEXT NOT NULL DEFAULT '',
 details TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_users_role_active ON users(role,active);
CREATE TABLE IF NOT EXISTS mentorship_requests (
 id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES users(id),
 alumni_id INTEGER NOT NULL REFERENCES alumni_profiles(user_id), message TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','accepted','rejected')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 purpose TEXT NOT NULL DEFAULT '', acceptance_message TEXT NOT NULL DEFAULT '',
 shared_methods TEXT NOT NULL DEFAULT '', shared_email TEXT NOT NULL DEFAULT '',
 shared_whatsapp TEXT NOT NULL DEFAULT '', shared_linkedin TEXT NOT NULL DEFAULT '',
 rejection_reason TEXT NOT NULL DEFAULT '', rejection_message TEXT NOT NULL DEFAULT '',
 responded_at TEXT, UNIQUE(student_id,alumni_id)
);
CREATE INDEX IF NOT EXISTS idx_requests_alumni ON mentorship_requests(alumni_id);
