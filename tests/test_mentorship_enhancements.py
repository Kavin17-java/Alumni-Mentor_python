"""Request validation, private contact sharing, legacy migration and role navigation."""
import sqlite3
from html.parser import HTMLParser

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from db import SQLiteStore
from mentorship import PURPOSES, REJECTION_REASONS

PASSWORD_HASH = generate_password_hash('MentorshipTest123!')


@pytest.fixture
def system(tmp_path):
    store = SQLiteStore(tmp_path / 'mentorship.db')
    app = create_app({'TESTING': True, 'CSRF_ENABLED': False, 'SECRET_KEY': 'mentorship-tests'}, store)
    ids = {role: store.create_user(role.title(), role + '@example.com', PASSWORD_HASH, role)
           for role in ('student', 'alumni', 'admin')}
    ids['other_student'] = store.create_user('Another Student', 'other-student@example.com', PASSWORD_HASH, 'student')
    ids['other_alumni'] = store.create_user('Another Alumni', 'other-alumni@example.com', PASSWORD_HASH, 'alumni')
    for key in ('alumni', 'other_alumni'):
        store.update_profile(ids[key], {'company': 'Example Labs', 'job_role': 'Engineer', 'graduation_year': 2021})
    with store.connection() as conn:
        conn.execute("UPDATE users SET department='Computer Science',batch=2027 WHERE id=?", (ids['student'],))

    def client(role='student'):
        result = app.test_client()
        if role != 'anonymous':
            with result.session_transaction() as sess:
                sess['user_id'] = ids[role]
                sess['session_version'] = 0
        return result
    return app, store, ids, client


def pending(system):
    _, store, ids, _ = system
    return store.create_request(ids['student'], ids['alumni'], 'Please help with my career.', 'Career Guidance')


def respond(system, request_id, role='alumni', **changes):
    data = {'status': 'accepted', 'methods': ['email'], 'shared_email': 'chosen-mentor@example.org'}
    data.update(changes)
    return system[3](role).post(f'/requests/{request_id}/status', data=data, follow_redirects=True)


@pytest.mark.parametrize('purpose', PURPOSES)
def test_required_purpose_persists_and_duplicate_stays_blocked(system, purpose):
    _, store, ids, client = system
    data = {'alumni_id': ids['alumni'], 'message': 'Guidance please', 'purpose': purpose}
    response = client().post('/requests/new', data=data, headers={'X-Requested-With': 'XMLHttpRequest'})
    assert response.status_code == 201
    assert store.list_requests(ids['student'])[0]['purpose'] == purpose
    assert client().post('/requests/new', data=data, headers={'X-Requested-With': 'XMLHttpRequest'}).status_code == 400
    html = client('alumni').get('/requests').text
    assert purpose in html and 'Computer Science' in html and 'Batch of 2027' in html


@pytest.mark.parametrize('purpose', ['', '   ', 'Unknown', '<script>bad</script>'])
def test_missing_or_invalid_purpose_never_creates_request(system, purpose):
    _, store, ids, client = system
    response = client().post('/requests/new', data={'alumni_id': ids['alumni'], 'message': 'Hello', 'purpose': purpose},
                             headers={'X-Requested-With': 'XMLHttpRequest'})
    assert response.status_code == 400 and store.list_requests(ids['student']) == []


@pytest.mark.parametrize('method,value', [('email', 'chosen-mentor@example.org'), ('whatsapp', '+91 98765 43210'),
                                         ('linkedin', 'https://www.linkedin.com/in/example-mentor/')])
def test_each_valid_contact_accepts_request_without_disclosing_login_email(system, method, value):
    _, store, ids, client = system
    request_id = pending(system)
    response = respond(system, request_id, methods=[method], **{'shared_' + method: value})
    assert response.status_code == 200
    record = store.list_requests(ids['student'])[0]
    assert record['status'] == 'accepted' and record['responded_at']
    assert record['shared_methods'] == method
    assert record['shared_' + method] == ('+919876543210' if method == 'whatsapp' else value)
    student_html = client().get('/requests').text
    assert 'Contact Your Mentor' in student_html and 'Batch of 2021' in student_html
    assert record['shared_' + method] in student_html
    assert 'alumni@example.com' not in student_html
    assert record['acceptance_message'] == ''


@pytest.mark.parametrize('data', [
    {'methods': []}, {'methods': ['sms']}, {'methods': ['email'], 'shared_email': ''},
    {'methods': ['email'], 'shared_email': 'bad'}, {'methods': ['email'], 'shared_email': 'x@example.com\r\nBcc:bad@example.com'},
    {'methods': ['email'], 'shared_email': '.mentor@example.com'},
    {'methods': ['email'], 'shared_email': 'mentor..name@example.com'},
    {'methods': ['email'], 'shared_email': 'mentor@example..com'},
    {'methods': ['email'], 'shared_email': 'mentor@-example.com'},
    {'methods': ['whatsapp'], 'shared_whatsapp': '9876543210'},
    {'methods': ['whatsapp'], 'shared_whatsapp': '+000000000'},
    {'methods': ['whatsapp'], 'shared_whatsapp': '+1234567890123456'},
    {'methods': ['whatsapp'], 'shared_whatsapp': '+91CALLME'},
    {'methods': ['linkedin'], 'shared_linkedin': 'javascript:alert(1)'},
    {'methods': ['linkedin'], 'shared_linkedin': 'https://linkedin.com.evil.test/in/mentor'},
    {'methods': ['linkedin'], 'shared_linkedin': 'https://linkedin.com@evil.test/in/mentor'},
    {'methods': ['linkedin'], 'shared_linkedin': 'http://linkedin.com/in/mentor'},
    {'methods': ['linkedin'], 'shared_linkedin': 'https://linkedin.com/company/example'},
    {'methods': ['linkedin'], 'shared_linkedin': 'https://linkedin.com/in/mentor?redirect=evil'},
    {'methods': ['email', 'whatsapp'], 'shared_whatsapp': ''},
    {'acceptance_message': 'x' * 1001},
])
def test_invalid_acceptance_is_atomic(system, data):
    request_id = pending(system)
    response = respond(system, request_id, **data)
    record = system[1].list_requests(system[2]['student'])[0]
    assert response.status_code == 200
    assert record['status'] == 'pending' and record['responded_at'] is None
    assert record['shared_methods'] == record['shared_email'] == record['shared_whatsapp'] == record['shared_linkedin'] == ''


def test_multiple_methods_message_escaping_and_repeated_response_protection(system):
    _, store, ids, client = system
    request_id = pending(system)
    message = 'Happy to help! <script>alert(1)</script>'
    respond(system, request_id, methods=['linkedin', 'email', 'whatsapp'], shared_whatsapp='+1 (415) 555-0123',
            shared_linkedin='https://linkedin.com/in/example-mentor', acceptance_message=message)
    record = store.list_requests(ids['student'])[0]
    assert record['shared_methods'] == 'email,whatsapp,linkedin' and record['acceptance_message'] == message
    html = client().get('/requests').text
    for text in ('Send Email', 'Open WhatsApp', 'Open LinkedIn', 'View Alumni Profile', '&lt;script&gt;'):
        assert text in html
    assert '<script>alert(1)</script>' not in html
    respond(system, request_id, status='rejected', rejection_reason='Other')
    respond(system, request_id, shared_email='overwrite@example.com')
    respond(system, request_id, add_contacts='1', shared_email='overwrite@example.com')
    assert store.list_requests(ids['student'])[0] == record


@pytest.mark.parametrize('role', ['student', 'alumni'])
@pytest.mark.parametrize('methods', [('email',), ('whatsapp',), ('linkedin',), ('email', 'whatsapp', 'linkedin')])
def test_shared_contact_actions_are_only_shown_to_students(system, role, methods):
    request_id = pending(system)
    contacts = {'email': 'chosen-mentor@example.org', 'whatsapp': '+919876543210',
                'linkedin': 'https://linkedin.com/in/example-mentor'}
    response = respond(system, request_id, methods=list(methods), acceptance_message='Happy to mentor you.',
                       **{'shared_' + method: value for method, value in contacts.items()})
    assert response.status_code == 200 and 'Request updated.' in response.text
    html = system[3](role).get('/requests').text
    assert 'Happy to mentor you.' in html
    assert 'These contact details are shared only for this mentorship request.' in html
    heading = 'Contact Your Mentor' if role == 'student' else 'Contact details shared with this student'
    assert heading in html
    actions = {
        'email': ('>Copy Email</button>', '>Send Email</a>', 'href="mailto:'),
        'whatsapp': ('>Copy</button>', 'Open WhatsApp', 'href="https://wa.me/'),
        'linkedin': ('Open LinkedIn', 'href="' + contacts['linkedin'] + '"'),
    }
    for method, value in contacts.items():
        assert (value in html) == (method in methods)
        for action in actions[method]:
            assert (action in html) == (role == 'student' and method in methods)
    assert ('data-copy=' in html) == (role == 'student' and bool({'email', 'whatsapp'}.intersection(methods)))


def test_unselected_contact_fields_are_not_saved(system):
    request_id = pending(system)
    respond(system, request_id, shared_whatsapp='+919999999999', shared_linkedin='https://linkedin.com/in/unselected')
    record = system[1].list_requests(system[2]['student'])[0]
    assert record['shared_whatsapp'] == record['shared_linkedin'] == ''


@pytest.mark.parametrize('reason', ['', *REJECTION_REASONS])
def test_rejection_optional_reason_and_message_without_contact_leak(system, reason):
    _, store, ids, client = system
    request_id = pending(system)
    respond(system, request_id, status='rejected', rejection_reason=reason, rejection_message='Please try another mentor.')
    record = store.list_requests(ids['student'])[0]
    assert record['status'] == 'rejected' and record['rejection_reason'] == reason and record['responded_at']
    assert record['shared_email'] == record['shared_methods'] == ''
    html = client().get('/requests').text
    assert 'Please try another mentor.' in html and 'Explore Other Mentors' in html
    assert 'chosen-mentor@example.org' not in html


def test_rejection_without_message_and_invalid_reason(system):
    request_id = pending(system)
    respond(system, request_id, status='rejected', rejection_reason='Invalid reason')
    assert system[1].list_requests(system[2]['student'])[0]['status'] == 'pending'
    respond(system, request_id, status='rejected', rejection_message='x' * 1001)
    assert system[1].list_requests(system[2]['student'])[0]['status'] == 'pending'
    respond(system, request_id, status='rejected')
    record = system[1].list_requests(system[2]['student'])[0]
    assert record['status'] == 'rejected' and record['rejection_message'] == ''


@pytest.mark.parametrize('role,code', [('anonymous',403), ('student',403), ('other_student',403), ('admin',403), ('other_alumni',200)])
@pytest.mark.parametrize('status', ['accepted', 'rejected'])
def test_only_receiving_alumni_can_respond(system, role, code, status):
    request_id = pending(system)
    response = respond(system, request_id, role=role, status=status)
    assert response.status_code == code
    assert system[1].list_requests(system[2]['student'])[0]['status'] == 'pending'


def test_private_details_excluded_from_unrelated_pages_admin_and_exports(system):
    _, store, ids, client = system
    request_id = pending(system)
    respond(system, request_id, methods=['email','whatsapp','linkedin'], shared_whatsapp='+919876543210',
            shared_linkedin='https://linkedin.com/in/private-for-student', acceptance_message='PRIVATE_RESPONSE_ONLY')
    secrets = ('chosen-mentor@example.org', '+919876543210', 'private-for-student', 'PRIVATE_RESPONSE_ONLY')
    for role in ('student', 'alumni'):
        assert all(value in client(role).get('/requests').text for value in secrets)
    for role in ('other_student','other_alumni','anonymous','admin'):
        for path in ('/requests', '/directory', f'/alumni/{ids["alumni"]}', '/reports'):
            assert all(value not in client(role).get(path, follow_redirects=True).text for value in secrets)
    for path in ('/admin/', '/admin/requests', '/admin/reports', '/admin/reports/export.csv', f'/admin/alumni/{ids["alumni"]}'):
        html = client('admin').get(path).text
        assert all(value not in html for value in secrets)
    assert client('admin').get('/requests').location.endswith('/admin/requests')
    assert store.monitor_requests()[0]['status'] == 'accepted'
    assert not any(key.startswith('shared_') or key == 'acceptance_message' for key in store.monitor_requests()[0])
    assert client().get('/requests').headers['Cache-Control'] == 'no-store'


@pytest.mark.parametrize('status', ['pending', 'rejected'])
def test_nonaccepted_requests_never_render_contact_fields_even_with_stale_data(system, status):
    _, store, ids, client = system
    request_id = pending(system)
    with store.connection() as conn:
        conn.execute('''UPDATE mentorship_requests SET status=?,shared_methods='email',
                        shared_email='stale-private@example.org' WHERE id=?''', (status, request_id))
    for role in ('student', 'alumni'):
        html = client(role).get('/requests').text
        assert 'stale-private@example.org' not in html
        assert 'data-copy=' not in html and 'mailto:' not in html
        assert 'Open WhatsApp' not in html and 'Open LinkedIn' not in html
    assert store.list_requests(ids['student'])[0]['shared_methods'] == ''


def test_legacy_accepted_request_can_receive_contacts_only_from_owner(system):
    _, store, ids, client = system
    request_id = pending(system)
    with store.connection() as conn:
        conn.execute("UPDATE mentorship_requests SET purpose='',status='accepted' WHERE id=?", (request_id,))
    before = store.list_requests(ids['student'])[0]
    for role in ('student', 'alumni'):
        html = client(role).get('/requests').text
        purpose_row = html.split('<div class="request-purpose">', 1)[1].split('</div>', 1)[0]
        assert '<strong>' not in purpose_row and before['created_at'][:10] in purpose_row
        assert 'Purpose not recorded' not in html
        assert 'data-copy=' not in html and 'mailto:' not in html
        assert 'Open WhatsApp' not in html and 'Open LinkedIn' not in html
    assert 'Contact information has not yet been provided' in client().get('/requests').text
    assert 'Add Contact Information' in client('alumni').get('/requests').text
    respond(system, request_id, role='other_alumni', add_contacts='1')
    assert store.list_requests(ids['student'])[0] == before
    respond(system, request_id, add_contacts='1')
    after = store.list_requests(ids['student'])[0]
    assert after['status'] == 'accepted' and after['shared_email'] == 'chosen-mentor@example.org'
    for key in ('id','message','created_at','purpose'):
        assert after[key] == before[key]


def test_add_contacts_cannot_bypass_pending_response_or_reopen_rejection(system):
    request_id = pending(system)
    respond(system, request_id, add_contacts='1')
    assert system[1].list_requests(system[2]['student'])[0]['status'] == 'pending'
    respond(system, request_id, status='rejected')
    respond(system, request_id, add_contacts='1')
    assert system[1].list_requests(system[2]['student'])[0]['status'] == 'rejected'


def test_csrf_and_inactive_sessions_cannot_respond(system):
    app, store, ids, client = system
    request_id = pending(system)
    app.config['CSRF_ENABLED'] = True
    alumni = client('alumni')
    data = {'status':'accepted','methods':'email','shared_email':'chosen@example.org'}
    assert alumni.post(f'/requests/{request_id}/status', data=data).status_code == 400
    alumni.get('/requests')
    with alumni.session_transaction() as sess:
        data['csrf_token'] = sess['csrf_token']
    store.set_active(ids['alumni'], 0)
    assert alumni.post(f'/requests/{request_id}/status', data=data).status_code == 403
    assert store.list_requests(ids['student'])[0]['status'] == 'pending'


def test_repeatable_version_two_upgrade_preserves_all_history(tmp_path):
    path = tmp_path / 'v2.db'
    # Fixed previous-release schema, independent of the current schema file.
    schema = '''
        CREATE TABLE users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,role TEXT NOT NULL CHECK(role IN ('student','alumni','admin')),
            active INTEGER NOT NULL DEFAULT 1,created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            department TEXT NOT NULL DEFAULT '',batch INTEGER,session_version INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE alumni_profiles(user_id INTEGER PRIMARY KEY REFERENCES users(id),
            industry TEXT NOT NULL DEFAULT '',expertise TEXT NOT NULL DEFAULT '',job_role TEXT NOT NULL DEFAULT '',
            graduation_year INTEGER,consent INTEGER NOT NULL DEFAULT 1,company TEXT NOT NULL DEFAULT '',
            department TEXT NOT NULL DEFAULT '',details TEXT NOT NULL DEFAULT '{}');
        CREATE TABLE mentorship_requests(id INTEGER PRIMARY KEY,student_id INTEGER NOT NULL REFERENCES users(id),
            alumni_id INTEGER NOT NULL REFERENCES alumni_profiles(user_id),message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','accepted','rejected')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(student_id,alumni_id));
    '''
    with sqlite3.connect(path) as conn:
        conn.executescript(schema)
        conn.executemany('INSERT INTO users(id,name,email,password_hash,role) VALUES(?,?,?,?,?)',
                         [(1,'Student','s@test.com','original-hash','student'),(2,'Mentor','m@test.com','mentor-hash','alumni')])
        conn.execute("INSERT INTO alumni_profiles(user_id,details) VALUES(2,?)", ('{"biography":"Existing biography"}',))
        for i, status in enumerate(('pending','accepted','rejected'), 1):
            # Different students preserve the existing uniqueness constraint.
            if i > 1:
                conn.execute("INSERT INTO users(id,name,email,password_hash,role) VALUES(?,? ,?,'hash','student')", (i+2,'Student',f's{i}@test.com'))
            conn.execute('INSERT INTO mentorship_requests(id,student_id,alumni_id,message,status,created_at) VALUES(?,?,2,?,?,?)',
                         (i, 1 if i == 1 else i+2, 'Original history', status, '2025-01-01'))
        conn.execute('PRAGMA user_version=2')
        before = conn.execute('SELECT * FROM mentorship_requests ORDER BY id').fetchall()
    store = SQLiteStore(path)
    store.init_db()
    store.init_db()
    with store.connection() as conn:
        assert [tuple(row) for row in conn.execute('SELECT id,student_id,alumni_id,message,status,created_at FROM mentorship_requests ORDER BY id')] == before
        assert conn.execute('PRAGMA foreign_key_check').fetchall() == []
        assert conn.execute('PRAGMA user_version').fetchone()[0] == 3
    assert store.get_profile(2)['biography'] == 'Existing biography'
    assert store.get_user(1)['password_hash'] == 'original-hash'
    legacy = store.list_requests(4)[0]
    assert legacy['status'] == 'accepted' and legacy['shared_methods'] == '' and legacy['responded_at'] is None


class Navigation(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.in_nav = False
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'nav' and values.get('aria-label') == 'Main navigation':
            self.in_nav = True
        if self.in_nav and tag == 'a':
            self.links.append(values['href'])

    def handle_endtag(self, tag):
        if tag == 'nav':
            self.in_nav = False


@pytest.mark.parametrize('role,links', [('anonymous',['/','/login','/register']), ('student',['/','/directory','/requests']),
                                     ('alumni',['/','/profile','/requests']), ('admin',['/admin/'])])
def test_role_navigation_and_home_actions(system, role, links):
    _, _, _, client = system
    home = client(role).get('/').text
    assert Navigation(home).links == links
    if role != 'anonymous':
        assert 'Get started' not in home and 'href="/login"' not in home and 'href="/register"' not in home
        assert 'Logout' in home
        path = '/admin/' if role == 'admin' else '/requests'
        if role != 'admin':
            assert Navigation(client(role).get(path).text).links == links
    if role != 'admin':
        assert 'Admin Dashboard' not in home


def test_admin_login_redirect_and_existing_profile_management(system):
    _, store, ids, client = system
    response = client('anonymous').post('/login', data={'email':'admin@example.com','password':'MentorshipTest123!'})
    assert response.status_code == 302 and response.location.endswith('/admin/')
    assert client('admin').get('/admin/alumni/add').status_code == 200
    assert client('alumni').post('/profile', data={'section':'skills','expertise':'Python, Flask'}).status_code == 302
    assert store.get_profile(ids['alumni'])['skills'] == ['Python','Flask']


def test_email_link_encodes_recipient_and_mentorship_subject(system):
    from urllib.parse import urlsplit, unquote, parse_qs

    class MailLinks(HTMLParser):
        def __init__(self, html):
            super().__init__()
            self.links = []
            self.feed(html)

        def handle_starttag(self, tag, attrs):
            href = dict(attrs).get('href', '')
            if tag == 'a' and href.startswith('mailto:'):
                self.links.append(href)

    request_id = pending(system)
    address = 'mentor+careers&support@example.org'
    respond(system, request_id, shared_email=address)
    html = system[3]().get('/requests').text
    links = MailLinks(html).links
    assert len(links) == 1
    parsed = urlsplit(links[0])
    assert unquote(parsed.path) == address and parsed.fragment == ''
    assert parse_qs(parsed.query) == {'subject': ['AlumniConnect Mentorship']}
    assert '%26' in links[0] and '%2B' in links[0] and '%20' in links[0]
    assert '>Copy Email</button>' in html and '>Send Email</a>' in html
