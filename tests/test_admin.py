"""Admin management, permissions, migrations and existing mentorship regression tests."""
import csv
import io
import sqlite3
import pytest
from werkzeug.security import check_password_hash, generate_password_hash
from app import create_app
from db import SQLiteStore
from profiles import SECTIONS


@pytest.fixture
def system(tmp_path):
    store = SQLiteStore(tmp_path / 'admin.db')
    app = create_app({'TESTING': True, 'CSRF_ENABLED': False, 'SECRET_KEY': 'test-only'}, store)
    ids = {role: store.create_user(role.title(), role + '@example.com', generate_password_hash('TestingPass123'), role)
           for role in ('admin', 'student', 'alumni')}
    store.update_profile(ids['alumni'], {'industry':'Technology','expertise':'Python','job_role':'Engineer',
                        'company':'Fictional Labs','department':'IT','graduation_year':2021,'skills':['Python']})
    return app, store, ids


def login(app, role):
    client = app.test_client()
    result = client.post('/login', data={'email':role + '@example.com','password':'TestingPass123'})
    assert result.status_code == 302
    return client


def new_alumni(**changes):
    data = {'name':'Fictional Mentor','email':'new@example.com','password':'TempPass123!', 'confirm_password':'TempPass123!'}
    data.update(changes)
    return data


def test_admin_login_dashboard_and_dynamic_statistics(system):
    app, store, ids = system
    client = login(app, 'admin')
    assert client.get('/admin/').status_code == 200
    store.create_request(ids['student'], ids['alumni'], 'Advice please')
    report = store.admin_analytics()
    assert (report['student_total'],report['alumni_total'],report['alumni_active'],report['total_requests'],report['pending']) == (1,1,1,1,1)
    assert report['industries'] == [{'label':'Technology','count':1}]
    assert report['batches'] == [{'label':'2021','count':1}]
    assert report['top_mentors'] == [{'label':'Alumni','count':1}]
    assert b'Advice please' in client.get('/admin/requests').data
    response = app.test_client().post('/login',data={'email':'admin@example.com','password':'TestingPass123'})
    assert response.location == '/admin/'


ADMIN_GET = ['/admin/','/admin/alumni','/admin/alumni/add','/admin/alumni/3','/admin/alumni/3/edit',
             '/admin/students','/admin/users/2/password','/admin/requests','/admin/reports','/admin/reports/export.csv','/admin/settings']
ADMIN_POST = ['/admin/alumni/add','/admin/alumni/3/edit','/admin/users/2/status','/admin/users/2/password','/admin/settings']


@pytest.mark.parametrize('role', ['anonymous','student','alumni'])
def test_every_admin_route_rejects_non_admin(system, role):
    app, store, ids = system
    client = app.test_client() if role == 'anonymous' else login(app, role)
    for path in ADMIN_GET:
        assert client.get(path).status_code == 403, path
    for path in ADMIN_POST:
        assert client.post(path,data=new_alumni(active='0')).status_code == 403, path
    assert store.get_user(ids['student'])['active'] == 1
    assert store.get_user_by_email('new@example.com') is None


def test_all_admin_screens_and_profile_sections_render(system):
    app, store, ids = system
    admin = login(app, 'admin')
    for path in ADMIN_GET:
        response = admin.get(path)
        assert response.status_code == 200, path
        assert b'scrypt:' not in response.data
    alumni = login(app, 'alumni')
    for section in SECTIONS:
        assert admin.get(f'/admin/alumni/{ids["alumni"]}/edit?section={section}').status_code == 200
        response = alumni.get(f'/profile?section={section}')
        assert response.status_code == 200
        assert b'name="consent"' not in response.data


@pytest.mark.parametrize('role', ['alumni','admin'])
def test_public_registration_is_student_only(system, role):
    app, store, _ = system
    client = app.test_client()
    response = client.post('/register',data=new_alumni(role=role))
    assert response.status_code == 200
    assert store.get_user_by_email('new@example.com') is None
    assert b'provided by your administrator' in client.get('/register').data
    assert b'<option value="alumni"' not in client.get('/register').data
    assert client.post('/register',data=new_alumni(role='student')).status_code == 302
    assert store.get_user_by_email('new@example.com')['role'] == 'student'


def test_admin_creates_complete_alumni_and_credentials_work(system):
    app, store, _ = system
    admin = login(app, 'admin')
    data = new_alumni(university='Shiv Nadar University Chennai',degree='B.Tech',department='IT',graduation_year='2021',
        company='Fictional Labs',job_role='Developer',industry='Technology',experience_years='3',expertise='Python, SQL',
        photo_url='https://example.com/portrait.jpg',biography='Fictional biography',location='Chennai',qualifications='M.Tech',
        mentorship_areas=['Career guidance','Technical skills'],custom_areas='Research',linkedin='https://example.com/linkedin',
        github='https://example.com/github',portfolio='https://example.com',scholar='https://example.com/research',
        **{'work_experience_company[]':['Example Studio'],'work_experience_designation[]':['Trainee'],
           'work_experience_start_year[]':['2021'],'work_experience_end_year[]':['2022'],'work_experience_description[]':['Fictional work'],
           'certifications_title[]':['Example certificate'],'certifications_description[]':['Fictional certification'],
           'achievements_title[]':['Example award'],'achievements_description[]':['Fictional achievement'],
           'projects_title[]':['Example project'],'projects_description[]':['Fictional project'],
           'links_title[]':['Research lab'],'links_url[]':['https://example.com/lab']})
    result = admin.post('/admin/alumni/add', data=data)
    assert result.status_code == 302
    user = store.get_user_by_email('new@example.com')
    assert user['role'] == 'alumni' and user['active'] == 1
    assert user['password_hash'] != data['password']
    assert check_password_hash(user['password_hash'], data['password'])
    profile = store.get_profile(user['id'])
    assert profile['skills'] == ['Python','SQL']
    assert profile['work_experience'][0]['company'] == 'Example Studio'
    assert profile['projects'][0]['title'] == 'Example project'
    assert profile['mentorship_areas'] == ['Career guidance','Technical skills','Research']
    assert profile['links'][0]['url'] == 'https://example.com/lab'
    assert user['id'] in [p['id'] for p in store.search_alumni()]
    client = app.test_client()
    assert client.post('/login',data={'email':user['email'],'password':data['password']}).location == '/profile'
    assert b'Fictional Labs' in admin.get(result.location).data


def test_only_identity_and_credentials_are_required(system):
    app, store, _ = system
    admin = login(app, 'admin')
    assert admin.post('/admin/alumni/add',data=new_alumni()).status_code == 302
    user = store.get_user_by_email('new@example.com')
    assert store.get_profile(user['id'])['graduation_year'] is None
    assert store.search_alumni()[-1]['id'] == user['id']


@pytest.mark.parametrize('change', [
    {'email':'ALUMNI@example.com'}, {'email':'invalid'}, {'name':''}, {'password':'short','confirm_password':'short'},
    {'confirm_password':'different'}, {'graduation_year':'1949'}, {'experience_years':'-1'},
    {'photo_url':'javascript:alert(1)'}, {'linkedin':'ftp://example.com'}, {'portfolio':'https://'},
    {'github':'https://user:secret@example.com'}, {'links_title[]':['Lab'],'links_url[]':['javascript:alert(1)']},
    {'work_experience_company[]':['Lab'],'work_experience_start_year[]':['2024'],'work_experience_end_year[]':['2020']},
    {'projects_description[]':['Title is missing']}, {'expertise':','.join(['skill' + str(i) for i in range(51)])},
])
def test_validation_and_duplicate_emails_are_atomic(system, change):
    app, store, _ = system
    admin = login(app, 'admin')
    result = admin.post('/admin/alumni/add',data=new_alumni(**change))
    assert result.status_code == 200
    assert b'toast error' in result.data
    assert len(store.manage_users('alumni')) == 1
    assert b'value="TempPass123!"' not in result.data


def test_section_edits_preserve_other_information_and_reject_escalation(system):
    app, store, ids = system
    admin = login(app, 'admin')
    user_id = ids['alumni']
    assert admin.post(f'/admin/alumni/{user_id}/edit',data={'section':'overview','name':'Updated Mentor','email':'mentor@example.com','biography':'New bio','active':'0','role':'admin'}).status_code == 302
    assert admin.post(f'/admin/alumni/{user_id}/edit',data={'section':'education','department':'CSE','graduation_year':'2022'}).status_code == 302
    profile = store.get_profile(user_id)
    assert profile['company'] == 'Fictional Labs' and profile['biography'] == 'New bio'
    assert profile['department'] == 'CSE' and profile['graduation_year'] == 2022
    assert profile['active'] == 1 and store.get_user(user_id)['role'] == 'alumni'
    assert store.search_alumni()[0]['name'] == 'Updated Mentor'
    assert admin.post(f'/admin/alumni/{user_id}/edit',data={'section':'overview','name':'Bad duplicate','email':'student@example.com'}).status_code == 200
    assert store.get_user(user_id)['name'] == 'Updated Mentor'


def test_alumni_can_edit_only_their_own_profile(system):
    app, store, ids = system
    other = store.create_alumni({'name':'Other Mentor','email':'other@example.com'},generate_password_hash('TestingPass123'))
    alumni = login(app, 'alumni')
    assert alumni.post('/profile',data={'section':'skills','expertise':'Flask, SQLite','user_id':other,'active':'0','consent':'0','role':'admin'}).status_code == 302
    assert store.get_profile(ids['alumni'])['expertise'] == 'Flask, SQLite'
    assert store.get_profile(other)['expertise'] == ''
    assert store.get_user(ids['alumni'])['active'] == 1
    assert store.get_user(ids['alumni'])['role'] == 'alumni'
    assert alumni.post(f'/admin/alumni/{other}/edit',data={'section':'skills','expertise':'Overwrite'}).status_code == 403
    assert login(app, 'student').post('/profile',data={'section':'skills','expertise':'Overwrite'}).status_code == 403


@pytest.mark.parametrize('role', ['student','alumni'])
def test_activation_blocks_login_and_existing_sessions_preserving_history(system, role):
    app, store, ids = system
    member = login(app, role)
    admin = login(app, 'admin')
    request_id = store.create_request(ids['student'],ids['alumni'],'Career advice')
    assert admin.post(f'/admin/users/{ids[role]}/status',data={'active':'0'}).status_code == 302
    assert store.get_user(ids[role])['active'] == 0
    assert member.get('/requests').status_code == 403
    assert app.test_client().post('/login',data={'email':role+'@example.com','password':'TestingPass123'}).status_code == 200
    if role == 'alumni':
        assert store.search_alumni() == [] and store.suggest_mentors('Python') == []
    with pytest.raises(ValueError):
        store.create_request(ids['student'],ids['alumni'],'Another request')
    assert store.list_requests(ids['student'])[0]['id'] == request_id
    assert admin.post(f'/admin/users/{ids[role]}/status',data={'active':'1'}).status_code == 302
    assert member.get('/requests').status_code == 403  # old sessions stay invalid
    assert login(app, role).get('/requests').status_code == 200
    assert store.search_alumni()[0]['id'] == ids['alumni']
    assert admin.post(f'/admin/users/{ids["admin"]}/status',data={'active':'0'}).status_code == 404


@pytest.mark.parametrize('role', ['student','alumni'])
def test_password_reset_hashes_credentials_and_revokes_sessions(system, role):
    app, store, ids = system
    member = login(app, role)
    admin = login(app, 'admin')
    response = admin.post(f'/admin/users/{ids[role]}/password',data={'password':'Replacement123!','confirm_password':'Replacement123!'})
    assert response.status_code == 302
    assert member.get('/requests').status_code == 403
    user = store.get_user(ids[role])
    assert check_password_hash(user['password_hash'],'Replacement123!')
    assert not check_password_hash(user['password_hash'],'TestingPass123')
    assert b'Replacement123!' not in admin.get(response.location).data
    assert app.test_client().post('/login',data={'email':user['email'],'password':'Replacement123!'}).status_code == 302
    assert admin.post(f'/admin/users/{ids[role]}/password',data={'password':'x','confirm_password':'x'}).status_code == 200
    assert check_password_hash(store.get_user(ids[role])['password_hash'],'Replacement123!')


def test_filters_monitoring_csv_and_request_ownership(system):
    app, store, ids = system
    admin = login(app, 'admin')
    request_id = store.create_request(ids['student'],ids['alumni'],'Private mentoring message')
    for query in ['q=Alumni','company=Fictional','industry=Technology','department=IT','batch=2021','status=active']:
        assert b'alumni@example.com' in admin.get('/admin/alumni?' + query).data
    for query in ['q=missing','company=missing','department=EEE','batch=2020','status=inactive',"q=%27+OR+1%3D1+--"]:
        assert b'alumni@example.com' not in admin.get('/admin/alumni?' + query).data
    assert b'student@example.com' in admin.get('/admin/students?q=Student&status=active').data
    assert b'student@example.com' not in admin.get('/admin/students?q=missing').data
    assert b'Private mentoring message' in admin.get('/admin/requests?status=pending').data
    assert b'Private mentoring message' not in admin.get('/admin/requests?status=accepted').data
    assert admin.post(f'/requests/{request_id}/status',data={'status':'accepted'}).status_code == 403
    assert store.list_requests(ids['student'])[0]['status'] == 'pending'
    alumni = login(app, 'alumni')
    assert alumni.post(f'/requests/{request_id}/status',data={'status':'accepted','methods':'email','shared_email':'chosen@example.com'}).status_code == 302
    assert store.admin_analytics()['accepted'] == 1
    store.update_profile(ids['alumni'], {'industry':'=FORMULA()'})
    response = admin.get('/admin/reports/export.csv')
    assert response.mimetype == 'text/csv'
    rows = list(csv.reader(io.StringIO(response.text)))
    assert ['Participation','accepted','1'] in rows
    assert ['industries',"'=FORMULA()",'1'] in rows
    assert 'example.com' not in response.text and 'Private mentoring message' not in response.text
    assert 'password' not in response.text.lower() and 'Alumni' not in response.text


def test_admin_mutations_require_csrf(system):
    app, store, ids = system
    admin = login(app, 'admin')
    app.config['CSRF_ENABLED'] = True
    for path in ADMIN_POST:
        assert admin.post(path,data=new_alumni(active='0')).status_code == 400
    assert admin.post('/admin/alumni/add',data=new_alumni(csrf_token='invalid-\u2603')).status_code == 400
    admin.get('/admin/')
    with admin.session_transaction() as sess:
        token = sess['csrf_token']
    assert admin.post(f'/admin/users/{ids["alumni"]}/status',data={'active':'0','csrf_token':token}).status_code == 302
    assert store.get_user(ids['alumni'])['active'] == 0


def test_admin_settings_requires_current_password_and_revokes_session(system):
    app, store, ids = system
    admin = login(app, 'admin')
    other_session = login(app, 'admin')
    data = {'current_password':'wrong','password':'NewAdminPass123!','confirm_password':'NewAdminPass123!'}
    assert admin.post('/admin/settings',data=data).status_code == 200
    assert check_password_hash(store.get_user(ids['admin'])['password_hash'],'TestingPass123')
    data['current_password'] = 'TestingPass123'
    assert admin.post('/admin/settings',data=data).location == '/login'
    assert other_session.get('/admin/').status_code == 403
    assert check_password_hash(store.get_user(ids['admin'])['password_hash'],'NewAdminPass123!')


LEGACY_SCHEMA = '''
CREATE TABLE users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE,password_hash TEXT NOT NULL,
role TEXT NOT NULL CHECK(role IN ('student','alumni')));
CREATE TABLE alumni_profiles(user_id INTEGER PRIMARY KEY REFERENCES users(id),industry TEXT NOT NULL,expertise TEXT NOT NULL,
job_role TEXT NOT NULL,graduation_year INTEGER NOT NULL,consent INTEGER NOT NULL DEFAULT 0 CHECK(consent IN (0,1)));
CREATE TABLE mentorship_requests(id INTEGER PRIMARY KEY,student_id INTEGER NOT NULL REFERENCES users(id),
alumni_id INTEGER NOT NULL REFERENCES alumni_profiles(user_id),message TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending'
CHECK(status IN ('pending','accepted','rejected')),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(student_id,alumni_id));
'''


def test_repeatable_migration_preserves_original_data_and_foreign_keys(tmp_path):
    path = tmp_path / 'legacy.db'
    with sqlite3.connect(path) as conn:
        conn.executescript(LEGACY_SCHEMA)
        conn.executemany('INSERT INTO users VALUES(?,?,?,?,?)',[(4,'Student','s@example.com','original-hash','student'),
            (9,'Mentor','m@example.com','mentor-hash','alumni'),(12,'Hidden','h@example.com','hidden-hash','alumni')])
        conn.executemany('INSERT INTO alumni_profiles VALUES(?,?,?,?,?,?)',[(9,'Tech','Python','Engineer',2021,1),(12,'Finance','SQL','Analyst',2020,0)])
        conn.execute("INSERT INTO mentorship_requests VALUES(17,4,9,'Original request','accepted','2025-01-01')")
    store = SQLiteStore(path)
    store.init_db()
    store.init_db()
    assert store.get_user(4)['password_hash'] == 'original-hash'
    assert store.get_user(4)['created_at'] is None
    assert store.get_profile(9)['expertise'] == 'Python'
    assert store.get_user(12)['active'] == 0
    assert store.list_requests(4)[0] == {'id':17,'student_id':4,'alumni_id':9,'message':'Original request',
        'status':'accepted','created_at':'2025-01-01','student_name':'Student','alumni_name':'Mentor',
        'student_department':'','student_batch':None,'purpose':'','acceptance_message':'','shared_methods':'',
        'shared_email':'','shared_whatsapp':'','shared_linkedin':'','rejection_reason':'','rejection_message':'','responded_at':None}
    admin_id = store.create_user('Admin','a@example.com','new-hash','admin')
    store.set_active(12,1)
    store.init_db()
    assert store.get_user(admin_id)['role'] == 'admin'
    assert store.get_user(12)['active'] == 1
    with store.connection() as conn:
        assert conn.execute('PRAGMA foreign_key_check').fetchall() == []
        assert conn.execute('PRAGMA foreign_keys').fetchone()[0] == 1
        assert conn.execute('PRAGMA user_version').fetchone()[0] == 3
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO mentorship_requests(student_id,alumni_id,message) VALUES(999,9,'Invalid')")


def test_migration_rolls_back_on_damaged_legacy_references(tmp_path):
    path = tmp_path / 'damaged.db'
    with sqlite3.connect(path) as conn:
        conn.executescript(LEGACY_SCHEMA)
        conn.execute("INSERT INTO alumni_profiles VALUES(99,'Tech','Python','Engineer',2021,1)")
    with pytest.raises(ValueError,match='foreign keys'):
        SQLiteStore(path).init_db()
    with sqlite3.connect(path) as conn:
        assert 'session_version' not in {r[1] for r in conn.execute('PRAGMA table_info(users)')}
        assert conn.execute('SELECT user_id FROM alumni_profiles').fetchone()[0] == 99


def test_secure_admin_cli(system, monkeypatch):
    app, store, _ = system
    monkeypatch.delenv('ADMIN_PASSWORD', raising=False)
    runner = app.test_cli_runner()
    result = runner.invoke(args=['create-admin','--email','cli@example.com','--name','CLI Admin'], input='CliPassword123!\nCliPassword123!\n')
    assert result.exit_code == 0
    assert 'CliPassword123!' not in result.output
    user = store.get_user_by_email('cli@example.com')
    assert user['role'] == 'admin' and check_password_hash(user['password_hash'],'CliPassword123!')
    monkeypatch.setenv('ADMIN_PASSWORD','EnvPassword123!')
    monkeypatch.setenv('ADMIN_EMAIL','env@example.com')
    monkeypatch.setenv('ADMIN_NAME','Environment Admin')
    assert runner.invoke(args=['create-admin']).exit_code == 0
    assert runner.invoke(args=['create-admin']).exit_code != 0
    assert runner.invoke(args=['init-db']).exit_code == 0


def test_seeds_never_overwrite_existing_accounts_or_requests(tmp_path, monkeypatch):
    import seed
    import seed_expanded
    path = tmp_path / 'seed.db'
    monkeypatch.setenv('DATABASE_PATH',str(path))
    store = SQLiteStore(path)
    store.init_db()
    admin_id = store.create_user('Admin owned','asha@example.com','private-hash','admin')
    seed_expanded.seed()
    seed.seed()
    student = store.get_user_by_email('student@example.com')
    mentor = store.get_user_by_email('ravi@example.com')
    store.update_profile(mentor['id'],{'company':'Admin chosen company','biography':'Admin chosen biography'})
    store.set_active(mentor['id'],0)
    with store.connection() as conn:
        conn.execute('UPDATE users SET name=? WHERE id=?',('Renamed student',student['id']))
    old_requests = store.monitor_requests()
    seed_expanded.seed()
    seed.seed()
    assert store.get_user(admin_id)['password_hash'] == 'private-hash'
    assert store.get_user(admin_id)['name'] == 'Admin owned'
    assert store.get_user(student['id'])['name'] == 'Renamed student'
    assert store.get_profile(mentor['id'])['company'] == 'Admin chosen company'
    assert store.get_profile(mentor['id'])['biography'] == 'Admin chosen biography'
    assert store.get_user(mentor['id'])['active'] == 0
    assert store.monitor_requests() == old_requests
