from app import create_app
from db import SQLiteStore


def test_full_mentoring_workflow(tmp_path):
    store = SQLiteStore(tmp_path / 'integration.db')
    app = create_app({'TESTING': True, 'CSRF_ENABLED': False}, store=store)
    student = app.test_client()
    alumni = app.test_client()
    for client, name, email, role in [
        (student, 'Demo Student', 'student@example.com', 'student'),
        (alumni, 'Demo Alumni', 'alumni@example.com', 'alumni'),
    ]:
        assert client.post('/register', data={'name': name, 'email': email,
                           'password': 'Password123', 'role': role}).status_code == 302
        assert client.post('/login', data={'email': email, 'password': 'Password123'}).status_code == 302
    a = store.get_user_by_email('alumni@example.com')['id']
    s = store.get_user_by_email('student@example.com')['id']
    assert alumni.post('/profile', data={'industry': 'Technology', 'expertise': 'Python',
                       'job_role': 'Engineer', 'graduation_year': '2022', 'consent': '1'}).status_code == 302
    assert student.get('/directory?expertise=Python').status_code == 200
    assert store.suggest_mentors('Python')[0]['id'] == a
    assert student.post('/requests/new', data={'alumni_id': a, 'message': 'Career advice'}).status_code == 302
    r = store.list_requests(s)[0]['id']
    assert student.post(f'/requests/{r}/status', data={'status': 'accepted'}).status_code == 403
    assert alumni.post(f'/requests/{r}/status', data={'status': 'accepted'}).status_code == 302
    assert store.list_requests(s)[0]['status'] == 'accepted'
    assert student.get('/reports').status_code == 200
    assert store.participation_report()['accepted'] == 1
    alumni.post('/profile', data={'industry': 'Technology', 'expertise': 'Python',
                'job_role': 'Engineer', 'graduation_year': '2022'})
    assert store.search_alumni() == []


def test_csrf_protection(tmp_path):
    app = create_app({'TESTING': True, 'DATABASE_PATH': str(tmp_path / 'csrf.db')})
    assert app.test_client().post('/register', data={}).status_code == 400
