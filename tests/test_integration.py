from app import create_app
from db import SQLiteStore
from werkzeug.security import generate_password_hash


def test_full_mentoring_workflow(tmp_path):
    store = SQLiteStore(tmp_path / 'integration.db')
    app = create_app({'TESTING': True, 'CSRF_ENABLED': False}, store=store)
    student = app.test_client()
    alumni = app.test_client()
    assert student.post('/register', data={'name':'Demo Student','email':'student@example.com',
                        'password':'Password123','role':'student'}).status_code == 302
    a = store.create_alumni({'name':'Demo Alumni','email':'alumni@example.com'}, generate_password_hash('Password123'))
    for client, email in [(student,'student@example.com'),(alumni,'alumni@example.com')]:
        assert client.post('/login',data={'email':email,'password':'Password123'}).status_code == 302
    s = store.get_user_by_email('student@example.com')['id']
    assert alumni.post('/profile', data={'section':'work','industry':'Technology','company':'Example Co',
                       'job_role':'Engineer'}).status_code == 302
    assert alumni.post('/profile',data={'section':'skills','expertise':'Python'}).status_code == 302
    assert alumni.post('/profile',data={'section':'education','graduation_year':'2022'}).status_code == 302
    assert student.get('/directory?expertise=Python').status_code == 200
    assert store.suggest_mentors('Python')[0]['id'] == a
    assert student.post('/requests/new', data={'alumni_id': a, 'message': 'Career advice', 'purpose': 'Career Guidance'}).status_code == 302
    r = store.list_requests(s)[0]['id']
    assert student.post(f'/requests/{r}/status', data={'status': 'accepted'}).status_code == 403
    assert alumni.post(f'/requests/{r}/status', data={'status': 'accepted', 'methods': 'email', 'shared_email': 'chosen@example.com'}).status_code == 302
    assert store.list_requests(s)[0]['status'] == 'accepted'
    assert student.get('/reports').status_code == 200
    assert store.participation_report()['accepted'] == 1
    # Alumni cannot hide or deactivate their own account using crafted fields.
    alumni.post('/profile', data={'section':'skills','expertise':'Python','active':'0','consent':'0'})
    assert store.search_alumni()[0]['id'] == a
    store.set_active(a, 0)
    assert store.search_alumni() == []
    assert store.list_requests(s)[0]['status'] == 'accepted'
    assert alumni.get('/profile').status_code == 403


def test_csrf_protection(tmp_path):
    app = create_app({'TESTING': True, 'DATABASE_PATH': str(tmp_path / 'csrf.db')})
    assert app.test_client().post('/register', data={}).status_code == 400
