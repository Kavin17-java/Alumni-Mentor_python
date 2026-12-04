"""Directory, professional profile privacy, permissions and mentorship integration."""
from html.parser import HTMLParser
import pytest
from werkzeug.security import generate_password_hash
from app import create_app
from db import SQLiteStore
from profiles import SECTIONS, public_profile


class PageElements(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.elements = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


@pytest.fixture
def network(tmp_path):
    store = SQLiteStore(tmp_path / 'profiles.db')
    app = create_app({'TESTING': True, 'CSRF_ENABLED': False, 'SECRET_KEY': 'isolated-profile-tests'}, store)
    password_hash = generate_password_hash('ProfileTest123!')
    ids = {
        'admin': store.create_user('Test Administrator','admin@example.com',password_hash,'admin'),
        'student': store.create_user('Test Student','student@example.com',password_hash,'student'),
    }
    data = {
        'name':'Asha Fictional','email':'private-login@example.com','company':'Example Engineering Labs',
        'job_role':'Platform Engineer','department':'Information Technology','graduation_year':2021,
        'industry':'Technology','expertise':'Python, Web development','skills':['Python','Web development'],
        'university':'Shiv Nadar University Chennai','degree':'B.Tech','qualifications':'Fictional advanced diploma',
        'education_accomplishments':'Capstone award','location':'Chennai, India','experience_years':4,
        'biography':'Builds reliable systems and enjoys mentoring students.','career_summary':'From graduate trainee to platform engineer.',
        'tools':'Docker, Git','current_start_year':2023,'work_location':'Chennai','current_description':'Owns platform reliability.',
        'mentorship_areas':['Higher studies','Internship preparation'],
        'work_experience':[{'company':'Previous Example Studio','designation':'Graduate Engineer','start_year':'2021','end_year':'2023','location':'Bengaluru','description':'Built service integrations.'}],
        'certifications':[{'title':'Example Cloud Certificate','issuer':'Fictional Institute','year':'2024','description':'A fictional qualification.','url':'https://example.com/credential'}],
        'achievements':[{'title':'Mentoring recognition','description':'Supported new graduates.','year':'2025'}],
        'projects':[{'title':'Learning Toolkit','description':'Resources for new developers.','technologies':'Python, Flask','url':'https://example.com/project'}],
        'linkedin':'https://example.com/demo/linkedin','github':'https://example.com/demo/github',
        'portfolio':'https://example.com/demo/portfolio','scholar':'https://example.com/demo/research',
        'links':[{'title':'Learning resources','url':'https://example.com/resources'}],
    }
    ids['alumni'] = store.create_alumni(data,password_hash)
    ids['other'] = store.create_alumni({'name':'Ravi Fictional','email':'ravi-private@example.com',
        'company':'Example Finance Studio','industry':'Finance','expertise':'Excel','skills':['Excel'],
        'mentorship_areas':['Career guidance']},password_hash)
    ids['inactive'] = store.create_alumni({'name':'Hidden Fictional','email':'hidden-private@example.com','expertise':'Python'},password_hash)
    store.set_active(ids['inactive'],0)

    def client(role='student'):
        result = app.test_client()
        if role != 'anonymous':
            user = store.get_user(ids[role])
            with result.session_transaction() as sess:
                sess['user_id'] = user['id']
                sess['session_version'] = user['session_version']
        return result
    return app, store, ids, client


def test_directory_cards_and_private_identity_exclusion(network):
    _, store, ids, client = network
    result = client().get('/directory')
    assert result.status_code == 200
    html = result.text
    for text in ['Asha Fictional','Platform Engineer','Example Engineering Labs','B.Tech','Information Technology',
                 'Batch of 2021','Chennai, India','4 years experience','Python','Higher studies','Further Details','Request Mentorship']:
        assert text in html
    assert 'Hidden Fictional' not in html
    assert 'private-login@example.com' not in html and 'ravi-private@example.com' not in html
    assert store.get_user(ids['alumni'])['password_hash'] not in html
    tags = PageElements(html).elements
    assert sum('data-request-mentor' in attrs for _, attrs in tags) == 2
    assert sum(tag == 'textarea' for tag, _ in tags) == 1  # One shared modal, no per-card textareas.
    assert sum(tag == 'dialog' for tag, _ in tags) == 1
    assert f'href="/alumni/{ids["alumni"]}"' in html
    assert 'Class of' not in html and 'Batch 2021' not in html


@pytest.mark.parametrize('query', [
    'name=asha','industry=technology','expertise=python','expertise=docker','company=engineering',
    'job_role=platform','department=information','graduation_year=2021','interest=higher+studies',
    'interest=internship','interest=reliable','name=Asha&industry=Technology&company=Example&department=Information&graduation_year=2021',
])
def test_expanded_directory_filters(network, query):
    _, _, _, client = network
    html = client().get('/directory?' + query).text
    assert 'Asha Fictional' in html
    assert 'Ravi Fictional' not in html and 'Hidden Fictional' not in html
    assert 'Clear Filters' in html


@pytest.mark.parametrize('query', ['name=missing','graduation_year=1949','graduation_year=oops','company=missing',
                                 'interest=unmatched-topic',"name=%27+OR+1%3D1+--",'interest=higher+studies&department=Finance'])
def test_empty_search_and_invalid_inputs(network, query):
    _, _, _, client = network
    result = client().get('/directory?' + query)
    assert result.status_code == 200
    assert 'No alumni match these filters' in result.text
    assert '0 alumni found' in result.text


def test_expanded_keyword_matching_is_deterministic_and_active_only(network):
    _, store, ids, _ = network
    for interest in ['PYTHON','Docker','Platform','Engineering Labs','higher studies','reliable systems']:
        matches = store.suggest_mentors(interest)
        assert matches[0]['id'] == ids['alumni']
        assert ids['inactive'] not in [p['id'] for p in matches]
    assert store.suggest_mentors('   ') == []
    assert store.suggest_mentors('and the for') == []


@pytest.mark.parametrize('section', list(SECTIONS))
def test_profile_sections_render_with_exactly_one_selected_panel(network, section):
    _, store, ids, client = network
    response = client().get(f'/alumni/{ids["alumni"]}?section={section}')
    assert response.status_code == 200
    html = response.text
    assert 'Asha Fictional' in html and 'Batch of 2021' in html
    assert 'private-login@example.com' not in html
    assert store.get_user(ids['alumni'])['password_hash'] not in html
    assert 'Edit Profile' not in html and 'Edit Section' not in html
    tags = PageElements(html).elements
    tabs = [attrs for _, attrs in tags if 'data-profile-tab' in attrs]
    panels = [attrs for _, attrs in tags if 'data-profile-panel' in attrs]
    assert len(tabs) == 7 and len(panels) == 7
    assert [tab['data-profile-tab'] for tab in tabs if 'aria-current' in tab] == [section]
    assert [panel['data-profile-panel'] for panel in panels if 'hidden' not in panel] == [section]
    assert f'/alumni/{ids["alumni"]}' not in response.headers.get('Location','')


def test_complete_profile_information_is_retrieved_without_invented_statistics(network):
    _, _, ids, client = network
    html = client().get(f'/alumni/{ids["alumni"]}').text
    for text in ['Fictional advanced diploma','Capstone award','Previous Example Studio','Graduate Engineer',
                 '2021 — 2023','Bengaluru','Owns platform reliability.','Docker','Example Cloud Certificate',
                 'Fictional Institute','Mentoring recognition','Learning Toolkit','Flask','Learning resources']:
        assert text in html
    assert '95%' not in html and 'mentees helped' not in html.lower()


@pytest.mark.parametrize('role', ['anonymous','student','alumni','other','admin'])
def test_active_and_inactive_profile_permissions(network, role):
    _, _, ids, client = network
    active = client(role).get(f'/alumni/{ids["alumni"]}')
    inactive = client(role).get(f'/alumni/{ids["inactive"]}')
    assert active.status_code == (403 if role == 'anonymous' else 200)
    assert inactive.status_code == (403 if role == 'anonymous' else 200 if role == 'admin' else 404)
    if role == 'admin':
        assert 'Inactive · Admin preview' in inactive.text and 'data-request-mentor=' not in inactive.text
    elif role != 'anonymous':
        assert 'Hidden Fictional' not in inactive.text


def test_non_alumni_and_invalid_sections_return_not_found(network):
    _, _, ids, client = network
    for path in [f'/alumni/{ids["student"]}',f'/alumni/{ids["admin"]}','/alumni/99999',
                 f'/alumni/{ids["alumni"]}?section=unknown']:
        assert client().get(path).status_code == 404


def test_authorized_edit_links_and_existing_permissions(network):
    _, store, ids, client = network
    own = client('alumni')
    assert 'href="/profile"' in own.get(f'/alumni/{ids["alumni"]}').text
    assert 'Edit Profile' in own.get(f'/alumni/{ids["alumni"]}').text
    assert 'Edit Profile' not in own.get(f'/alumni/{ids["other"]}').text
    admin = client('admin')
    assert f'href="/admin/alumni/{ids["alumni"]}/edit"' in admin.get(f'/alumni/{ids["alumni"]}').text
    assert own.post(f'/admin/alumni/{ids["other"]}/edit',data={'section':'skills','expertise':'overwrite'}).status_code == 403
    assert client().post('/profile',data={'section':'skills','expertise':'overwrite'}).status_code == 403
    assert client().post(f'/admin/alumni/{ids["alumni"]}/edit',data={'section':'skills','expertise':'overwrite'}).status_code == 403
    assert own.post('/profile',data={'section':'skills','expertise':'Flask, SQLite','tools':'Git','user_id':ids['other'],'active':'0'}).status_code == 302
    assert store.get_profile(ids['other'])['expertise'] == 'Excel'
    assert store.get_user(ids['alumni'])['active'] == 1
    assert 'SQLite' in client().get(f'/alumni/{ids["alumni"]}').text
    assert 'Asha Fictional' in client().get('/directory?expertise=sqlite').text
    assert admin.post(f'/admin/alumni/{ids["other"]}/edit',data={'section':'work','company':'Updated Example Labs','job_role':'Analyst'}).status_code == 302
    assert 'Updated Example Labs' in client().get(f'/alumni/{ids["other"]}').text
    assert 'Ravi Fictional' in client().get('/directory?company=Updated').text


@pytest.mark.parametrize('bad_url', ['javascript:alert(1)','data:text/html,hello','ftp://example.com','//example.com',
                                   'https://user:secret@example.com','https://example.com\\@evil.example','https://example.com/\x00test'])
def test_unsafe_imported_urls_are_never_rendered(network, bad_url):
    _, store, ids, client = network
    store.update_profile(ids['alumni'], {'photo_url':bad_url,'linkedin':bad_url,'portfolio':bad_url,
        'links':[{'title':'Unsafe resource','url':bad_url}],
        'certifications':[{'title':'Unsafe credential','url':bad_url}],
        'projects':[{'title':'Unsafe project','url':bad_url}]})
    html = client().get(f'/alumni/{ids["alumni"]}?section=links').text
    attrs = PageElements(html).elements
    assert not any(a.get('href') == bad_url or a.get('src') == bad_url for _, a in attrs)
    assert 'linkedin-button' not in html and 'Unsafe resource' not in html
    admin = client('admin')
    response = admin.post(f'/admin/alumni/{ids["alumni"]}/edit',data={'section':'links','linkedin':bad_url})
    assert response.status_code == 200 and 'toast error' in response.text


def test_safe_external_links_and_nested_highlight_validation(network):
    _, store, ids, client = network
    html = client().get(f'/alumni/{ids["alumni"]}?section=links').text
    external = [attrs for tag,attrs in PageElements(html).elements if tag == 'a' and attrs.get('href','').startswith('https://example.com')]
    assert len(external) >= 9
    assert all(a.get('target') == '_blank' and {'noopener','noreferrer'} <= set(a.get('rel','').split()) for a in external)
    admin = client('admin')
    invalid = {'section':'highlights','certifications_title[]':['Bad certificate'],'certifications_url[]':['javascript:alert(1)']}
    assert admin.post(f'/admin/alumni/{ids["alumni"]}/edit',data=invalid).status_code == 200
    assert store.get_profile(ids['alumni'])['certifications'][0]['title'] == 'Example Cloud Certificate'
    invalid['certifications_url[]'] = ['https://example.com/valid']
    invalid['certifications_year[]'] = ['9999']
    assert admin.post(f'/admin/alumni/{ids["alumni"]}/edit',data=invalid).status_code == 200


def test_missing_optional_information_and_empty_subsections(network):
    _, store, ids, client = network
    minimal = store.create_alumni({'name':'Minimal Example','email':'minimal-private@example.com'},generate_password_hash('ProfileTest123!'))
    for section in SECTIONS:
        response = client().get(f'/alumni/{minimal}?section={section}')
        assert response.status_code == 200
        assert 'None' not in response.text and 'Undefined' not in response.text
        assert 'minimal-private@example.com' not in response.text
    assert 'Highlights will appear here' in client().get(f'/alumni/{minimal}?section=highlights').text
    store.update_profile(minimal, {'projects':[{'title':'Only project','description':'Fictional project'}]})
    html = client().get(f'/alumni/{minimal}?section=highlights').text
    assert 'Only project' in html
    assert '>Certifications<' not in html and '>Achievements<' not in html
    assert public_profile(store.get_profile(minimal))['initials'] == 'ME'


def test_public_projection_removes_private_and_unknown_fields_and_escapes_html(network):
    _, store, ids, client = network
    store.update_profile(ids['alumni'], {'contact_email':'private-contact@example.com','phone':'PRIVATE_PHONE',
                                       'biography':'<script>alert("test")</script>'})
    projection = public_profile(store.get_profile(ids['alumni']))
    assert not {'email','password_hash','phone','contact_email','consent','session_version'} & projection.keys()
    html = client().get(f'/alumni/{ids["alumni"]}').text
    assert 'private-contact@example.com' not in html and 'PRIVATE_PHONE' not in html
    assert '<script>alert(' not in html and '&lt;script&gt;' in html


def test_modal_request_submission_status_duplicate_and_csrf(network):
    app, store, ids, make_client = network
    student = make_client()
    headers = {'X-Requested-With':'XMLHttpRequest'}
    data = {'alumni_id':ids['alumni'],'message':'Please guide me on internships.','purpose':'Internship Preparation'}
    assert student.post('/requests/new',data={**data,'message':'   '},headers=headers).status_code == 400
    assert student.post('/requests/new',data={**data,'message':'x'*501},headers=headers).status_code == 400
    response = student.post('/requests/new',data=data,headers=headers)
    assert response.status_code == 201 and response.json['status'] == 'pending'
    assert response.json['requests_url'] == '/requests'
    assert student.post('/requests/new',data=data,headers=headers).status_code == 400
    assert len(store.list_requests(ids['student'])) == 1
    for path in ['/directory',f'/alumni/{ids["alumni"]}']:
        html = student.get(path).text
        assert 'Request pending' in html
        assert f'data-request-mentor="{ids["alumni"]}"' not in html
    record = store.list_requests(ids['student'])[0]
    assert make_client('admin').post(f'/requests/{record["id"]}/status',data={'status':'accepted'}).status_code == 403
    assert make_client('other').post(f'/requests/{record["id"]}/status',data={'status':'accepted'}).status_code == 302
    assert store.list_requests(ids['student'])[0]['status'] == 'pending'
    assert make_client('alumni').post(f'/requests/{record["id"]}/status',data={'status':'accepted','methods':'email','shared_email':'chosen@example.com'}).status_code == 302
    assert 'Request accepted' in student.get(f'/alumni/{ids["alumni"]}').text
    assert student.post('/requests/new',data={**data,'alumni_id':ids['inactive']},headers=headers).status_code == 400
    app.config['CSRF_ENABLED'] = True
    assert student.post('/requests/new',data={**data,'alumni_id':ids['other']},headers=headers).status_code == 400
    with student.session_transaction() as sess:
        token = sess['csrf_token']
    assert student.post('/requests/new',data={**data,'alumni_id':ids['other'],'csrf_token':token},headers=headers).status_code == 201


def test_existing_admin_and_seed_preservation_with_rich_demo_profiles(network, monkeypatch):
    _, store, ids, client = network
    import seed_expanded
    admin = client('admin')
    assert admin.get('/admin/').status_code == 200
    assert admin.get('/admin/alumni').status_code == 200
    assert 'Generate secure password' not in admin.get('/admin/alumni/add').text
    monkeypatch.setenv('DATABASE_PATH',str(store.path))
    original = store.get_profile(ids['alumni'])
    seed_expanded.seed()
    demo = store.get_profile(store.get_user_by_email('asha@example.com')['id'])
    for field in ('biography','career_summary','university','work_experience','skills','certifications','achievements','projects','mentorship_areas','portfolio'):
        assert demo[field]
    assert 'linkedin' not in demo  # No fabricated real-person links.
    store.update_profile(demo['id'], {'biography':'Administrator-authored biography'})
    seed_expanded.seed()
    assert store.get_profile(demo['id'])['biography'] == 'Administrator-authored biography'
    assert store.get_profile(ids['alumni']) == original
