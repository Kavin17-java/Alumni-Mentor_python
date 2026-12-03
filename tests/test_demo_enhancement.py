"""Missing-only demo enrichment must never alter authored data or account history."""
import json
import pytest
from werkzeug.security import generate_password_hash
from db import SQLiteStore
from demo_profiles import SEED_ALUMNI, professional_example
from enhance_demo_profiles import enhance, main, missing


@pytest.fixture
def legacy_demo(tmp_path, monkeypatch):
    import seed
    path = tmp_path / 'existing.db'
    monkeypatch.setenv('DATABASE_PATH', str(path))
    seed.seed()
    store = SQLiteStore(path)
    return store


def snapshot(store, table):
    with store.connection() as conn:
        return [dict(row) for row in conn.execute(f'SELECT * FROM {table} ORDER BY 1')]


def test_preview_is_read_only_and_missing_database_is_never_created(legacy_demo, tmp_path):
    store = legacy_demo
    before = store.path.read_bytes()
    result = enhance(store.path)
    assert len(result['changes']) == 3
    assert store.path.read_bytes() == before
    absent = tmp_path / 'do-not-create.db'
    with pytest.raises(ValueError, match='not found'):
        enhance(absent, apply=True)
    assert not absent.exists()


def test_apply_fills_missing_only_and_preserves_users_status_and_history(legacy_demo):
    store = legacy_demo
    asha = store.get_user_by_email('asha@example.com')['id']
    ravi = store.get_user_by_email('ravi@example.com')['id']
    student = store.get_user_by_email('student@example.com')['id']
    request = store.create_request(student, ravi, 'Original mentorship history')
    with store.connection() as conn:
        conn.execute("UPDATE mentorship_requests SET status='accepted' WHERE id=?", (request,))
    store.update_profile(asha, {'biography':'My edited biography', 'company':'My chosen company',
        'department':'My department','experience_years':0,'skills':['Custom skill'],
        'certifications':[{'title':'My certificate','description':''}],
        'projects':[{'title':'My project','description':''}],
        'linkedin':'https://example.com/supplied-professional-link'})
    store.set_active(asha,0)
    before_profiles = {p['user_id']:p for p in snapshot(store,'alumni_profiles')}
    before_users, before_requests = snapshot(store,'users'), snapshot(store,'mentorship_requests')
    assert len(enhance(store.path,apply=True)['changes']) == 3
    for after in snapshot(store,'alumni_profiles'):
        before = before_profiles[after['user_id']]
        for field,value in before.items():
            if field != 'details' and not missing(value):
                assert after[field] == value
        for field,value in json.loads(before['details']).items():
            if not missing(value):
                assert json.loads(after['details'])[field] == value
    profile = store.get_profile(asha)
    assert profile['biography'] == 'My edited biography' and profile['experience_years'] == 0
    assert profile['skills'] == ['Custom skill']
    assert profile['linkedin'] == 'https://example.com/supplied-professional-link'
    assert profile['certifications'] == [{'title':'My certificate','description':''}]
    for field in ('university','degree','location','work_experience','achievements','mentorship_areas','portfolio'):
        assert profile[field]
    assert snapshot(store,'users') == before_users
    assert snapshot(store,'mentorship_requests') == before_requests
    first_profiles = snapshot(store,'alumni_profiles')
    assert enhance(store.path,apply=True)['changes'] == []
    assert snapshot(store,'alumni_profiles') == first_profiles


@pytest.mark.parametrize('refresh_generated', [False, True])
@pytest.mark.parametrize('difference', ['name','password','role','industry','batch','email'])
def test_manually_created_or_ambiguous_accounts_are_skipped(tmp_path,difference,refresh_generated):
    store = SQLiteStore(tmp_path / 'manual.db')
    store.init_db()
    name, email, role, password = 'Asha Kumar','asha@example.com','alumni','DemoPass123'
    if difference == 'name': name = 'Administrator-created alumnus'
    if difference == 'password': password = 'PrivateUserPassword123!'
    if difference == 'role': role = 'admin'
    if difference == 'email': email = 'manually-created@example.com'
    user = store.create_user(name,email,generate_password_hash(password),role)
    if role == 'alumni':
        store.update_profile(user, {'industry':'Finance' if difference == 'industry' else 'Technology',
                                   'graduation_year':2020 if difference == 'batch' else 2022})
    before_users, before_profiles = snapshot(store,'users'),snapshot(store,'alumni_profiles')
    assert enhance(store.path,apply=True,refresh_generated=refresh_generated)['changes'] == []
    assert snapshot(store,'users') == before_users
    assert snapshot(store,'alumni_profiles') == before_profiles


def test_author_entered_expertise_is_used_for_missing_skills(legacy_demo):
    store = legacy_demo
    asha = store.get_user_by_email('asha@example.com')['id']
    ravi = store.get_user_by_email('ravi@example.com')['id']
    store.update_profile(asha,{'expertise':'Rust, Go','skills':[],'biography':'   '})
    store.update_profile(ravi,{'expertise':'','skills':['TypeScript']})
    enhance(store.path,apply=True)
    assert store.get_profile(asha)['skills'] == ['Rust','Go']
    assert store.get_profile(asha)['expertise'] == 'Rust, Go'
    assert store.get_profile(asha)['biography'].strip()
    assert store.get_profile(ravi)['expertise'] == 'TypeScript'
    assert store.get_profile(ravi)['skills'] == ['TypeScript']


def test_empty_collections_and_blank_core_fields_get_professional_defaults(legacy_demo):
    store = legacy_demo
    asha = store.get_user_by_email('asha@example.com')['id']
    store.update_profile(asha,{'industry':'','expertise':'','job_role':'','department':'','company':'',
                             'graduation_year':None,'work_experience':[],'projects':[]})
    enhance(store.path,apply=True)
    profile = store.get_profile(asha)
    assert profile['company'] and profile['job_role'] == 'Software Engineer'
    assert profile['industry'] == 'Technology' and profile['graduation_year'] == 2022
    assert profile['skills'] == ['Python','Web development']
    assert profile['work_experience'] and profile['projects']
    assert not profile.get('linkedin')


def test_transaction_rolls_back_if_existing_details_are_invalid(legacy_demo):
    store = legacy_demo
    asha = store.get_user_by_email('asha@example.com')['id']
    ravi = store.get_user_by_email('ravi@example.com')['id']
    before = store.get_profile(asha)
    with store.connection() as conn:
        conn.execute('UPDATE alumni_profiles SET details=? WHERE user_id=?',('invalid JSON',ravi))
    with pytest.raises(ValueError):
        enhance(store.path,apply=True)
    assert store.get_profile(asha) == before


def test_command_defaults_to_preview_and_uses_selected_database(legacy_demo,capsys):
    store = legacy_demo
    before = snapshot(store,'alumni_profiles')
    assert main([]) == 0
    assert 'Preview only; no records changed' in capsys.readouterr().out
    assert snapshot(store,'alumni_profiles') == before
    assert main(['--database',str(store.path),'--apply']) == 0
    output = capsys.readouterr().out
    assert 'Updated 3 recognized fictional alumni profiles' in output
    assert 'DemoPass123' not in output and 'password_hash' not in output


def test_examples_are_varied_complete_and_contain_no_invented_linkedin_accounts():
    examples = [professional_example(record) for record in SEED_ALUMNI]
    assert len({p['biography'] for p in examples}) == 15
    assert len({p['projects'][0]['title'] for p in examples}) == 15
    assert len({p['company'] for p in examples}) == 6
    for profile in examples:
        for field in ('biography','university','degree','department','company','job_role','location','skills',
                      'work_experience','certifications','achievements','projects','mentorship_areas','portfolio'):
            assert profile[field]
        assert profile['portfolio'].startswith('https://example.com/demo/')
        assert not {'linkedin','github','password_hash','email','name','active'} & profile.keys()


@pytest.mark.parametrize('source', ['enhancer', 'expanded_seed'])
def test_refresh_replaces_only_exact_generated_fields_and_preserves_history(legacy_demo, source):
    from demo_profile_legacy import legacy_professional_example, legacy_expanded_profile
    store = legacy_demo
    record = SEED_ALUMNI[0]
    mentor = store.get_user_by_email(record[1])['id']
    student = store.get_user_by_email('student@example.com')['id']
    generated = (legacy_professional_example if source == 'enhancer' else legacy_expanded_profile)(record)
    store.update_profile(mentor, generated)
    edited_work = [{**generated['work_experience'][0], 'description': 'My own employment description.'}]
    store.update_profile(mentor, {'work_experience': edited_work, 'skills': ['Authored skill'],
                                 'linkedin': 'https://www.linkedin.com/in/authored-profile', 'custom_note': 'Keep this'})
    request = store.create_request(student, mentor, 'Preserve my request', 'Career Guidance')
    store.update_request_status(request, mentor, 'accepted', methods=['email'], shared_email='mentor-contact@example.com',
                                acceptance_message='Preserve my response')
    manual = store.create_alumni({'name':'Manual Mentor', 'email':'manual@example.com', **generated},
                                 generate_password_hash('DemoPass123'))
    before_users, before_requests = snapshot(store, 'users'), snapshot(store, 'mentorship_requests')
    manual_before = store.get_profile(manual)
    before_bytes = store.path.read_bytes()
    preview = enhance(store.path, refresh_generated=True)
    assert store.path.read_bytes() == before_bytes
    assert 'biography' in next(item['fields'] for item in preview['changes'] if item['name'] == 'Asha Kumar')
    enhance(store.path, apply=True, refresh_generated=True)
    profile = store.get_profile(mentor)
    updated = professional_example(record)
    for field in ('biography', 'company', 'career_summary', 'qualifications', 'certifications', 'achievements', 'projects', 'links'):
        assert profile[field] == updated[field]
    assert profile['work_experience'] == edited_work and profile['skills'] == ['Authored skill']
    assert profile['linkedin'] == 'https://www.linkedin.com/in/authored-profile'
    assert profile['custom_note'] == 'Keep this'
    assert store.get_profile(manual) == manual_before
    assert snapshot(store, 'users') == before_users
    assert snapshot(store, 'mentorship_requests') == before_requests
    assert enhance(store.path, apply=True, refresh_generated=True)['changes'] == []


def test_refresh_flag_defaults_to_preview_and_preserves_authored_descriptions(legacy_demo, capsys):
    from demo_profile_legacy import legacy_professional_example
    store = legacy_demo
    mentor = store.get_user_by_email('asha@example.com')['id']
    store.update_profile(mentor, legacy_professional_example(SEED_ALUMNI[0]))
    store.update_profile(mentor, {'biography':'My own biography', 'company':'My chosen employer',
                                 'projects':[{'title':'My project','description':'Keep my work'}]})
    before = snapshot(store,'alumni_profiles')
    assert main(['--database',str(store.path),'--refresh-generated']) == 0
    assert 'Preview only' in capsys.readouterr().out
    assert snapshot(store,'alumni_profiles') == before
    assert main(['--database',str(store.path),'--refresh-generated','--apply']) == 0
    profile = store.get_profile(mentor)
    assert profile['biography'] == 'My own biography' and profile['company'] == 'My chosen employer'
    assert profile['projects'] == [{'title':'My project','description':'Keep my work'}]


def test_generated_descriptions_are_professional_without_per_profile_disclaimers():
    for record in SEED_ALUMNI:
        profile = professional_example(record)
        text = ' '.join(str(profile[field]) for field in ('company','biography','career_summary','qualifications','current_description'))
        for field in ('work_experience','certifications','achievements','projects','links'):
            text += ' '.join(str(value) for row in profile[field] for key,value in row.items() if key != 'url')
        for phrase in ('fictional','example company','example graduate','sample professional','demonstration alumnus'):
            assert phrase not in text.lower()
