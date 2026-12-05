"""Render startup provisioning through the existing administrator CLI."""
import pytest
from werkzeug.security import check_password_hash, generate_password_hash
from app import create_app


STARTUP_ARGS = ['create-admin', '--if-missing', '--name', 'Administrator']


@pytest.fixture
def startup(tmp_path, monkeypatch):
    monkeypatch.setenv('ADMIN_EMAIL', 'Render.Admin@example.com')
    monkeypatch.setenv('ADMIN_PASSWORD', 'TestProvisioning123!')
    monkeypatch.delenv('ADMIN_NAME', raising=False)
    monkeypatch.setenv('DATABASE_PATH', str(tmp_path / 'render.db'))
    app = create_app({'TESTING': True, 'CSRF_ENABLED': False, 'SECRET_KEY': 'test-only'})
    return app, app.extensions['store']


def snapshot(store):
    with store.connection() as conn:
        return {table: [tuple(row) for row in conn.execute(f'SELECT * FROM {table} ORDER BY 1')]
                for table in ('users', 'alumni_profiles', 'mentorship_requests')}


def test_startup_creates_hashed_admin_from_environment_and_can_log_in(startup):
    app, store = startup
    result = app.test_cli_runner().invoke(args=STARTUP_ARGS)
    assert result.exit_code == 0, result.output
    user = store.get_user_by_email('render.admin@example.com')
    assert user['role'] == 'admin' and user['name'] == 'Administrator'
    assert user['active'] == 1
    assert user['password_hash'] != 'TestProvisioning123!'
    assert check_password_hash(user['password_hash'], 'TestProvisioning123!')
    assert 'TestProvisioning123!' not in result.output
    assert user['password_hash'] not in result.output
    client = app.test_client()
    assert client.post('/login', data={'email': user['email'], 'password': 'TestProvisioning123!'}).location == '/admin/'
    assert client.get('/admin/').status_code == 200


@pytest.mark.parametrize('active', [0, 1])
def test_repeated_startup_preserves_every_record_and_admin_password(startup, monkeypatch, active):
    app, store = startup
    student = store.create_user('Student', 'student@example.com', 'student-hash', 'student')
    alumni = store.create_alumni({'name': 'Alumni', 'email': 'alumni@example.com', 'company': 'Example'}, 'alumni-hash')
    store.create_request(student, alumni, 'Please advise me')
    before = snapshot(store)
    runner = app.test_cli_runner()
    assert runner.invoke(args=STARTUP_ARGS).exit_code == 0
    after = snapshot(store)
    assert after['users'][:-1] == before['users']
    assert after['alumni_profiles'] == before['alumni_profiles']
    assert after['mentorship_requests'] == before['mentorship_requests']
    admin = store.get_user_by_email('render.admin@example.com')
    store.reset_password(admin['id'], generate_password_hash('ChangedInSettings123!'))
    with store.connection() as conn:
        conn.execute('UPDATE users SET active=? WHERE id=?', (active, admin['id']))
    before = snapshot(store)
    monkeypatch.setenv('ADMIN_EMAIL', ' RENDER.ADMIN@example.com ')
    monkeypatch.setenv('ADMIN_PASSWORD', 'DifferentEnvironment123!')
    result = runner.invoke(args=STARTUP_ARGS)
    assert result.exit_code == 0 and 'already exists' in result.output
    assert 'DifferentEnvironment123!' not in result.output
    assert snapshot(store) == before
    # An existing admin never requires another password or a hidden prompt.
    monkeypatch.delenv('ADMIN_PASSWORD')
    assert runner.invoke(args=STARTUP_ARGS).exit_code == 0
    assert snapshot(store) == before


@pytest.mark.parametrize('role', ['student', 'alumni'])
def test_startup_rejects_email_collision_without_promoting_or_changing_user(startup, role):
    app, store = startup
    store.create_user('Existing member', 'render.admin@example.com', 'original-hash', role)
    before = snapshot(store)
    result = app.test_cli_runner().invoke(args=STARTUP_ARGS)
    assert result.exit_code != 0
    assert 'non-admin account' in result.output
    assert 'TestProvisioning123!' not in result.output
    assert snapshot(store) == before


@pytest.mark.parametrize('changes', [
    {'ADMIN_EMAIL': 'invalid'},
    {'ADMIN_EMAIL': ''},
    {'ADMIN_PASSWORD': 'short'},
    {'ADMIN_PASSWORD': ''},
    {'ADMIN_PASSWORD': 'x' * 129},
    {'ADMIN_PASSWORD': None},
    {'ADMIN_EMAIL': None},
])
def test_invalid_or_missing_configuration_creates_no_admin(startup, monkeypatch, changes):
    app, store = startup
    for key, value in changes.items():
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, value)
    before = snapshot(store)
    result = app.test_cli_runner().invoke(args=STARTUP_ARGS)
    assert result.exit_code != 0
    assert snapshot(store) == before
    for password in ('TestProvisioning123!', 'short', 'x' * 129):
        assert password not in result.output


def test_startup_initializes_again_when_host_provides_a_fresh_database(startup, tmp_path, monkeypatch):
    app, original_store = startup
    assert app.test_cli_runner().invoke(args=STARTUP_ARGS).exit_code == 0
    original = snapshot(original_store)
    # Simulate a replacement filesystem using a new path, without deleting data.
    monkeypatch.setenv('DATABASE_PATH', str(tmp_path / 'replacement' / 'render.db'))
    replacement = create_app({'TESTING': True})
    replacement_store = replacement.extensions['store']
    assert replacement_store.get_user_by_email('render.admin@example.com') is None
    assert replacement.test_cli_runner().invoke(args=STARTUP_ARGS).exit_code == 0
    admin = replacement_store.get_user_by_email('render.admin@example.com')
    assert admin['role'] == 'admin'
    assert check_password_hash(admin['password_hash'], 'TestProvisioning123!')
    assert snapshot(original_store) == original
