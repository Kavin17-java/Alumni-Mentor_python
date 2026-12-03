"""Shared profile fields and server validation for admin and alumni forms."""
import re
from datetime import date
from urllib.parse import urlsplit

SECTIONS = {
    'overview': ('Overview', [('name', 'Full name', 'text'), ('email', 'Email address', 'email'),
        ('photo_url', 'Profile photograph URL', 'url'), ('location', 'Location', 'text'), ('biography', 'Professional biography', 'textarea'),
        ('career_summary', 'Career summary', 'textarea')]),
    'education': ('Education', [('university', 'University', 'text'), ('degree', 'Degree', 'text'),
        ('department', 'Department', 'text'), ('graduation_year', 'Batch year', 'number'), ('qualifications', 'Additional qualifications', 'textarea'),
        ('education_accomplishments', 'Educational accomplishments', 'textarea')]),
    'work': ('Work Experience', [('company', 'Current company', 'text'), ('job_role', 'Current designation', 'text'),
        ('industry', 'Industry', 'text'), ('experience_years', 'Years of experience', 'number'),
        ('current_start_year', 'Current role start year', 'number'), ('work_location', 'Work location', 'text'),
        ('current_description', 'Current responsibilities', 'textarea')]),
    'skills': ('Skills & Expertise', [('tools', 'Tools and technologies (comma separated)', 'text')]),
    'highlights': ('Professional Highlights', []),
    'mentorship': ('Mentorship Areas', []),
    'links': ('Professional Links', [('linkedin', 'LinkedIn', 'url'), ('github', 'GitHub', 'url'),
        ('portfolio', 'Personal portfolio', 'url'), ('scholar', 'Google Scholar / research profile', 'url')]),
}
COLLECTIONS = {
    'work': [('work_experience', 'Previous work experience', [('company', 'Company'), ('designation', 'Designation'), ('start_year', 'Start year'), ('end_year', 'End year'), ('location', 'Location'), ('description', 'Description')])],
    'highlights': [
        ('certifications', 'Certifications', [('title', 'Certification name'), ('issuer', 'Issuing organization'), ('year', 'Year'), ('description', 'Description'), ('url', 'Credential link')]),
        ('achievements', 'Achievements', [('title', 'Achievement title'), ('description', 'Description'), ('year', 'Year')]),
        ('projects', 'Projects', [('title', 'Project title'), ('description', 'Description'), ('technologies', 'Technologies used'), ('url', 'Project or repository link')]),
    ],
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
        if parsed.scheme not in ('https', 'http') or not parsed.hostname or parsed.username or parsed.password or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value) or '\\' in value:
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
        if isinstance(value, str) and len(value) > (5000 if key in ('biography', 'career_summary', 'qualifications', 'education_accomplishments', 'current_description', 'expertise') else 500):
            raise ValueError('One of the profile fields is too long.')
    if section == 'overview':
        identity(data['name'], data['email'])
        data['email'] = data['email'].lower()
        url_valid(data['photo_url'])
    for field in ('graduation_year', 'experience_years', 'current_start_year'):
        if field in data:
            try:
                data[field] = int(data[field]) if data[field] else None
            except ValueError:
                raise ValueError('Enter a valid numeric year or experience.') from None
            if data[field] is not None and not ((0 <= data[field] <= 80) if field == 'experience_years' else (1950 <= data[field] <= date.today().year)):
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
            if 'url' in row:
                url_valid(row['url'])
            if row.get('year') and (not row['year'].isdigit() or not 1950 <= int(row['year']) <= date.today().year):
                raise ValueError('Enter a valid highlight year.')
    if section == 'links':
        for key, _, _ in SECTIONS['links'][1]:
            url_valid(data[key])
    for key in ('skills', 'mentorship_areas'):
        if key in data and (len(data[key]) > 50 or any(len(v) > 100 for v in data[key])):
            raise ValueError('Use at most 50 skills or mentorship areas, each under 100 characters.')
    return data


def safe_url(value):
    """Validate on read as well, including old/imported profile information."""
    if not isinstance(value, str):
        return ''
    try:
        url_valid(value)
        return value
    except ValueError:
        return ''


def public_profile(source):
    """An explicit professional-data projection; never pass account data to views."""
    fields = {'id', 'name', 'active', 'industry', 'expertise', 'job_role', 'graduation_year', 'company', 'department'}
    fields.update(key for _, items in SECTIONS.values() for key, _, _ in items if key != 'email')
    profile = {key: source.get(key) for key in fields}
    for key in ('photo_url', 'linkedin', 'github', 'portfolio', 'scholar'):
        profile[key] = safe_url(profile.get(key))
    profile['skills'] = list(dict.fromkeys(s.strip() for s in (source.get('skills') or (source.get('expertise') or '').split(',')) if isinstance(s, str) and s.strip()))
    profile['mentorship_areas'] = [area for area in source.get('mentorship_areas', []) if isinstance(area, str) and area.strip()]
    for collections in COLLECTIONS.values():
        for key, _, row_fields in collections:
            profile[key] = []
            for row in source.get(key, []):
                if not isinstance(row, dict):
                    continue
                entry = {field: row.get(field, '') for field, _ in row_fields}
                if 'url' in entry:
                    entry['url'] = safe_url(entry['url'])
                if any(entry.values()):
                    profile[key].append(entry)
    name_parts = (profile.get('name') or '').split()
    profile['initials'] = ''.join(part[0] for part in (name_parts[:1] + name_parts[-1:] if len(name_parts) > 1 else name_parts)).upper() or 'AC'
    return profile
