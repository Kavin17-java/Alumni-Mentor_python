"""Shared profile fields and server validation for admin and alumni forms."""
import re
from datetime import date
from urllib.parse import urlsplit

SECTIONS = {
    'overview': ('Overview', [('name', 'Full name', 'text'), ('email', 'Email address', 'email'),
        ('photo_url', 'Profile photograph URL', 'url'), ('location', 'Location', 'text'), ('biography', 'Professional biography', 'textarea')]),
    'education': ('Education', [('university', 'University', 'text'), ('degree', 'Degree', 'text'),
        ('department', 'Department', 'text'), ('graduation_year', 'Batch year', 'number'), ('qualifications', 'Additional qualifications', 'textarea')]),
    'work': ('Work Experience', [('company', 'Current company', 'text'), ('job_role', 'Current designation', 'text'),
        ('industry', 'Industry', 'text'), ('experience_years', 'Years of experience', 'number')]),
    'skills': ('Skills & Expertise', []),
    'highlights': ('Professional Highlights', []),
    'mentorship': ('Mentorship Areas', []),
    'links': ('Professional Links', [('linkedin', 'LinkedIn', 'url'), ('github', 'GitHub', 'url'),
        ('portfolio', 'Personal portfolio', 'url'), ('scholar', 'Google Scholar / research profile', 'url')]),
}
COLLECTIONS = {
    'work': [('work_experience', 'Previous work experience', [('company', 'Company'), ('designation', 'Designation'), ('start_year', 'Start year'), ('end_year', 'End year'), ('description', 'Description')])],
    'highlights': [(key, title, [('title', 'Title'), ('description', 'Description')]) for key, title in
        [('certifications', 'Certifications'), ('achievements', 'Achievements'), ('projects', 'Projects')]],
    'links': [('links', 'Additional professional links', [('title', 'Title'), ('url', 'URL')])],
}
MENTORSHIP_AREAS = ['Career guidance', 'Internship preparation', 'Placement preparation', 'Interview preparation',
                    'Higher studies', 'Technical skills', 'Entrepreneurship']


def identity(name, email):
    if not name.strip() or len(name.strip()) > 100 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or len(email) > 254:
        raise ValueError('Enter a name and a valid email address.')


def password_valid(password):
    if not 8 <= len(password) <= 128:
        raise ValueError('Passwords must contain 8 to 128 characters.')


def url_valid(value):
    if not value:
        return
    try:
        parsed = urlsplit(value)
        if parsed.scheme not in ('https', 'http') or not parsed.hostname or parsed.username or parsed.password or any(c.isspace() for c in value):
            raise ValueError
        parsed.port
    except ValueError:
        raise ValueError('Use a valid http:// or https:// professional or photograph URL.') from None


def raw_section(form, section):
    data = {key: form.get(key, '').strip() for key, _, _ in SECTIONS[section][1]}
    for key, _, fields in COLLECTIONS.get(section, []):
        columns = [form.getlist(f'{key}_{field}[]') for field, _ in fields]
        data[key] = [{field: (column[i].strip() if i < len(column) else '') for (field, _), column in zip(fields, columns)}
                     for i in range(max((len(c) for c in columns), default=0))]
        data[key] = [row for row in data[key] if any(row.values())]
    if section == 'skills':
        data['skills'] = [v.strip() for v in form.get('expertise', '').split(',') if v.strip()]
        data['expertise'] = ', '.join(dict.fromkeys(data['skills']))
    if section == 'mentorship':
        data['mentorship_areas'] = list(dict.fromkeys(form.getlist('mentorship_areas') +
            [v.strip() for v in form.get('custom_areas', '').split(',') if v.strip()]))
    return data


def validate_section(form, section):
    if section not in SECTIONS:
        raise ValueError('Choose a valid profile section.')
    data = raw_section(form, section)
    for key, value in data.items():
        if isinstance(value, str) and len(value) > (5000 if key in ('biography', 'qualifications', 'expertise') else 500):
            raise ValueError('One of the profile fields is too long.')
    if section == 'overview':
        identity(data['name'], data['email'])
        data['email'] = data['email'].lower()
        url_valid(data['photo_url'])
    for field in ('graduation_year', 'experience_years'):
        if field in data:
            try:
                data[field] = int(data[field]) if data[field] else None
            except ValueError:
                raise ValueError('Enter a valid numeric year or experience.') from None
            if data[field] is not None and not ((1950 <= data[field] <= date.today().year) if field == 'graduation_year' else (0 <= data[field] <= 80)):
                raise ValueError('Enter a valid batch year or years of experience.')
    for key, _, fields in COLLECTIONS.get(section, []):
        if len(data[key]) > 30:
            raise ValueError('Use at most 30 entries per collection.')
        for row in data[key]:
            if any(len(v) > 3000 for v in row.values()):
                raise ValueError('An entry is too long.')
            if key == 'work_experience':
                if not row['company']:
                    raise ValueError('Each previous work entry needs a company.')
                for year in ('start_year', 'end_year'):
                    if row[year] and (not row[year].isdigit() or not 1950 <= int(row[year]) <= date.today().year):
                        raise ValueError('Enter valid previous work years.')
                if row['start_year'] and row['end_year'] and int(row['start_year']) > int(row['end_year']):
                    raise ValueError('Work end year must follow the start year.')
            elif not row['title']:
                raise ValueError('Each highlight or link needs a title.')
            if key == 'links':
                if not row['url']:
                    raise ValueError('Each custom link needs a URL.')
                url_valid(row['url'])
    if section == 'links':
        for key, _, _ in SECTIONS['links'][1]:
            url_valid(data[key])
    for key in ('skills', 'mentorship_areas'):
        if key in data and (len(data[key]) > 50 or any(len(v) > 100 for v in data[key])):
            raise ValueError('Use at most 50 skills or mentorship areas, each under 100 characters.')
    return data
