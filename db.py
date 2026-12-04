import sqlite3
import json
import re
from pathlib import Path
from contextlib import contextmanager
from datetime import date
from mentorship import PURPOSES, validate_response


class SQLiteStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        try:
            yield conn
            conn.commit()
        except sqlite3.IntegrityError as exc:
            conn.rollback()
            raise ValueError('Duplicate or invalid record.') from exc
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self):
        from migrations import migrate
        migrate(self.path)

    def create_user(self, name, email, password_hash, role):
        if not name.strip() or '@' not in email or not password_hash or role not in ('student', 'alumni', 'admin'):
            raise ValueError('Invalid account details.')
        with self.connection() as conn:
            result = conn.execute('INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,CURRENT_TIMESTAMP)',
                                  (name.strip(), email.strip().lower(), password_hash, role))
            return result.lastrowid

    def get_user(self, user_id):
        with self.connection() as conn:
            row = conn.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
            return dict(row) if row else None

    def get_user_by_email(self, email):
        with self.connection() as conn:
            row = conn.execute('SELECT * FROM users WHERE email=?', (email.strip().lower(),)).fetchone()
            return dict(row) if row else None

    def save_profile(self, user_id, industry, expertise, job_role, graduation_year, consent):
        user = self.get_user(user_id)
        if not user or user['role'] != 'alumni':
            raise ValueError('Only alumni can create profiles.')
        if not all(v.strip() for v in (industry, expertise, job_role)) or not 1950 <= graduation_year <= date.today().year or consent not in (0, 1):
            raise ValueError('Invalid profile details.')
        with self.connection() as conn:
            conn.execute('''INSERT INTO alumni_profiles(user_id,industry,expertise,job_role,graduation_year,consent) VALUES(?,?,?,?,?,?)
                ON CONFLICT(user_id) DO UPDATE SET industry=excluded.industry, expertise=excluded.expertise,
                job_role=excluded.job_role, graduation_year=excluded.graduation_year, consent=excluded.consent''',
                (user_id, industry.strip(), expertise.strip(), job_role.strip(), graduation_year, consent))
            # Legacy seed/store interface only; web forms never accept consent.
            conn.execute('UPDATE users SET active=? WHERE id=?', (consent, user_id))

    def get_profile(self, user_id):
        with self.connection() as conn:
            row = conn.execute('SELECT u.id,u.name,u.email,u.active,p.* FROM alumni_profiles p JOIN users u ON u.id=p.user_id WHERE u.id=?', (user_id,)).fetchone()
            if not row:
                return None
            return self._profile_row(row)

    @staticmethod
    def _profile_row(row):
        values = dict(row)
        # Account and searchable relational columns always take precedence.
        profile = {**json.loads(values.pop('details') or '{}'), **values}
        profile.setdefault('skills', [s.strip() for s in profile.get('expertise', '').split(',') if s.strip()])
        return profile

    def search_alumni(self, industry='', expertise='', job_role='', graduation_year=None, name='', company='', department=''):
        sql = "SELECT u.id,u.name,u.active,p.industry,p.expertise,p.job_role,p.graduation_year,p.company,p.department,p.details FROM alumni_profiles p JOIN users u ON u.id=p.user_id WHERE u.active=1 AND u.role='alumni'"
        params = []
        for column, value in [('p.industry', industry), ('p.job_role', job_role), ('u.name', name), ('p.company', company), ('p.department', department)]:
            if value.strip():
                sql += ' AND instr(lower(' + column + '), lower(?)) > 0'
                params.append(value.strip())
        if expertise.strip():
            sql += " AND (instr(lower(p.expertise),lower(?))>0 OR instr(lower(COALESCE(json_extract(p.details,'$.skills'),'')),lower(?))>0 OR instr(lower(COALESCE(json_extract(p.details,'$.tools'),'')),lower(?))>0)"
            params += [expertise.strip()] * 3
        if graduation_year is not None:
            sql += ' AND p.graduation_year=?'
            params.append(graduation_year)
        with self.connection() as conn:
            return [self._profile_row(row) for row in conn.execute(sql + ' ORDER BY u.name,u.id', params)]

    def suggest_mentors(self, interest):
        terms = set(re.findall(r'[\w+#.]+', interest.casefold())) - {'a', 'an', 'the', 'and', 'in', 'for', 'with', 'to', 'of'}
        if not terms:
            return []
        ranked = []
        for profile in self.search_alumni():
            score = 0
            for weight, fields in [(4, ('expertise', 'skills', 'mentorship_areas', 'tools')),
                                   (2, ('industry', 'company', 'job_role', 'department')),
                                   (1, ('biography', 'career_summary'))]:
                text = ' '.join(str(profile.get(field) or '') for field in fields).casefold()
                score += weight * sum(term in text for term in terms)
            if score:
                ranked.append((score, profile))
        ranked.sort(key=lambda pair: (-pair[0], pair[1]['name'].casefold(), pair[1]['id']))
        return [profile for _, profile in ranked]

    def create_request(self, student_id, alumni_id, message, purpose='Other'):
        student = self.get_user(student_id)
        profile = self.get_profile(alumni_id)
        if not student or student['role'] != 'student' or not student['active'] or not profile or not profile['active']:
            raise ValueError('Request not permitted.')
        if not 1 <= len(message.strip()) <= 500:
            raise ValueError('Message must contain 1 to 500 characters.')
        if purpose not in PURPOSES:
            raise ValueError('Choose a purpose of mentorship.')
        with self.connection() as conn:
            result = conn.execute('''INSERT INTO mentorship_requests(student_id,alumni_id,message,purpose)
                SELECT s.id,p.user_id,?,? FROM users s JOIN alumni_profiles p ON p.user_id=?
                JOIN users a ON a.id=p.user_id
                WHERE s.id=? AND s.role='student' AND s.active=1 AND a.role='alumni' AND a.active=1''',
                                  (message.strip(), purpose, alumni_id, student_id))
            if result.rowcount != 1:
                raise ValueError('Request not permitted.')
            return result.lastrowid

    def list_requests(self, user_id):
        with self.connection() as conn:
            rows = conn.execute('''SELECT r.*,s.name AS student_name,a.name AS alumni_name,
                s.department AS student_department,s.batch AS student_batch
                FROM mentorship_requests r JOIN users s ON s.id=r.student_id JOIN users a ON a.id=r.alumni_id
                WHERE r.student_id=? OR r.alumni_id=? ORDER BY r.id DESC''', (user_id,user_id))
            requests = [dict(row) for row in rows]
            for item in requests:
                # Private contacts never enter pending or rejected view data.
                if item['status'] != 'accepted':
                    for key in ('shared_methods', 'shared_email', 'shared_whatsapp', 'shared_linkedin'):
                        item[key] = ''
            return requests

    def update_request_status(self, request_id, alumni_id, status, methods=(), add_contacts=False, **values):
        alumni = self.get_user(alumni_id)
        if not alumni or alumni['role'] != 'alumni' or not alumni['active']:
            raise ValueError('Request not permitted.')
        data = validate_response(status, methods, **values)
        if add_contacts and status != 'accepted':
            raise ValueError('Only accepted requests can receive contact details.')
        with self.connection() as conn:
            required_status = 'accepted' if add_contacts else 'pending'
            legacy_only = " AND shared_methods='' AND shared_email='' AND shared_whatsapp='' AND shared_linkedin=''" if add_contacts else ''
            assignments = ','.join(key + '=?' for key in data)
            result = conn.execute(f"""UPDATE mentorship_requests SET status=?,{assignments},
                responded_at=COALESCE(responded_at,CURRENT_TIMESTAMP)
                WHERE id=? AND alumni_id=? AND status=? {legacy_only}
                AND EXISTS(SELECT 1 FROM users WHERE id=mentorship_requests.alumni_id AND role='alumni' AND active=1)""",
                                  (status, *data.values(), request_id, alumni_id, required_status))
            if result.rowcount != 1:
                raise ValueError('Request not found or cannot be updated.')

    def participation_report(self):
        with self.connection() as conn:
            report = {'visible_alumni': conn.execute("SELECT count(*) FROM alumni_profiles p JOIN users u ON u.id=p.user_id WHERE u.active=1 AND u.role='alumni'").fetchone()[0],
                      'total_requests': 0, 'pending': 0, 'accepted': 0, 'rejected': 0}
            for row in conn.execute('SELECT status,count(*) AS n FROM mentorship_requests GROUP BY status'):
                report[row['status']] = row['n']
                report['total_requests'] += row['n']
            return report

    @staticmethod
    def _write_profile(conn, user_id, data):
        """Whitelist relational fields; nested profile collections live in JSON."""
        row = conn.execute('SELECT details FROM alumni_profiles WHERE user_id=?', (user_id,)).fetchone()
        details = json.loads(row['details']) if row else {}
        conn.execute('INSERT OR IGNORE INTO alumni_profiles(user_id) VALUES(?)', (user_id,))
        relational = {'industry', 'expertise', 'job_role', 'graduation_year', 'company', 'department'}
        for key, value in data.items():
            if key in relational:
                conn.execute(f'UPDATE alumni_profiles SET {key}=? WHERE user_id=?', (value, user_id))
            elif key not in ('name', 'email', 'active', 'role', 'consent', 'id', 'user_id', 'password_hash'):
                details[key] = value
        conn.execute('UPDATE alumni_profiles SET details=? WHERE user_id=?', (json.dumps(details), user_id))
        if 'name' in data and 'email' in data:
            conn.execute('UPDATE users SET name=?,email=? WHERE id=?', (data['name'], data['email'], user_id))

    def create_alumni(self, data, password_hash):
        with self.connection() as conn:
            cursor = conn.execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,'alumni',CURRENT_TIMESTAMP)",
                                  (data['name'], data['email'], password_hash))
            user_id = cursor.lastrowid
            self._write_profile(conn, user_id, data)
            return user_id

    def update_profile(self, user_id, data):
        with self.connection() as conn:
            user = conn.execute("SELECT id FROM users WHERE id=? AND role='alumni'", (user_id,)).fetchone()
            if not user:
                raise ValueError('Alumni account not found.')
            self._write_profile(conn, user_id, data)

    def set_active(self, user_id, active):
        if active not in (0, 1):
            raise ValueError('Invalid account status.')
        with self.connection() as conn:
            cursor = conn.execute("UPDATE users SET active=?,session_version=session_version+1 WHERE id=? AND role IN ('student','alumni')", (active, user_id))
            if cursor.rowcount != 1:
                raise ValueError('Student or alumni account not found.')

    def reset_password(self, user_id, password_hash):
        with self.connection() as conn:
            result = conn.execute('UPDATE users SET password_hash=?,session_version=session_version+1 WHERE id=?', (password_hash, user_id))
            if result.rowcount != 1:
                raise ValueError('Account not found.')

    def manage_users(self, role, filters=None):
        filters = filters or {}
        sql = '''SELECT u.id,u.name,u.email,u.role,u.active,u.created_at,
            CASE WHEN u.role='alumni' THEN p.department ELSE u.department END AS department,
            CASE WHEN u.role='alumni' THEN p.graduation_year ELSE u.batch END AS batch,
            p.company,p.job_role,p.industry,p.details,
            (SELECT count(*) FROM mentorship_requests r WHERE r.student_id=u.id OR r.alumni_id=u.id) AS request_count
            FROM users u LEFT JOIN alumni_profiles p ON p.user_id=u.id WHERE u.role=?'''
        params = [role]
        if filters.get('q'):
            sql += ' AND (instr(lower(u.name),lower(?))>0 OR instr(lower(u.email),lower(?))>0)'
            params += [filters['q']] * 2
        for key, column in [('company', 'p.company'), ('industry', 'p.industry'),
                            ('department', "CASE WHEN u.role='alumni' THEN p.department ELSE u.department END")]:
            if filters.get(key):
                sql += f' AND instr(lower({column}),lower(?))>0'
                params.append(filters[key])
        if filters.get('batch'):
            sql += " AND (CASE WHEN u.role='alumni' THEN p.graduation_year ELSE u.batch END)=CAST(? AS INTEGER)"
            params.append(filters['batch'])
        if filters.get('status') in ('active', 'inactive'):
            sql += ' AND u.active=?'
            params.append(int(filters['status'] == 'active'))
        with self.connection() as conn:
            users = [dict(row) for row in conn.execute(sql + ' ORDER BY u.id DESC', params)]
            for user in users:
                user['photo_url'] = json.loads(user.pop('details') or '{}').get('photo_url', '')
            return users

    def monitor_requests(self, status='', q=''):
        # Explicit monitoring projection: never fetch per-student shared contacts.
        sql = '''SELECT r.id,r.student_id,r.alumni_id,r.message,r.status,r.created_at,r.purpose,
                 s.name AS student_name,a.name AS alumni_name FROM mentorship_requests r
                 JOIN users s ON s.id=r.student_id JOIN users a ON a.id=r.alumni_id WHERE 1=1'''
        params = []
        if status in ('pending', 'accepted', 'rejected'):
            sql += ' AND r.status=?'
            params.append(status)
        if q:
            sql += ' AND (instr(lower(s.name),lower(?))>0 OR instr(lower(a.name),lower(?))>0)'
            params += [q, q]
        with self.connection() as conn:
            return [dict(r) for r in conn.execute(sql + ' ORDER BY r.id DESC', params)]

    def admin_analytics(self):
        report = self.participation_report()
        with self.connection() as conn:
            for role in ('student', 'alumni'):
                report[role + '_total'] = conn.execute('SELECT count(*) FROM users WHERE role=?', (role,)).fetchone()[0]
                report[role + '_active'] = conn.execute('SELECT count(*) FROM users WHERE role=? AND active=1', (role,)).fetchone()[0]
                report[role + '_inactive'] = report[role + '_total'] - report[role + '_active']
            for key, column in [('industries', "COALESCE(NULLIF(p.industry,''),'Unspecified')"),
                                ('batches', "COALESCE(CAST(p.graduation_year AS TEXT),'Unspecified')")]:
                report[key] = [dict(r) for r in conn.execute(f'''SELECT {column} AS label,count(*) AS count
                    FROM alumni_profiles p JOIN users u ON u.id=p.user_id WHERE u.role='alumni' GROUP BY {column} ORDER BY count DESC,label''')]
            report['top_mentors'] = [dict(r) for r in conn.execute('''SELECT u.name AS label,count(*) AS count
                FROM mentorship_requests r JOIN users u ON u.id=r.alumni_id GROUP BY u.id ORDER BY count DESC,u.name LIMIT 5''')]
        return report
