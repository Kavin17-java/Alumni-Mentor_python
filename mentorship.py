"""Small, shared validation rules for per-request mentorship responses."""
import re
from urllib.parse import urlsplit

from profiles import identity, url_valid

PURPOSES = ('Career Guidance', 'Internship Preparation', 'Placement Preparation',
            'Interview Preparation', 'Higher Studies', 'Technical Guidance', 'Entrepreneurship', 'Other')
REJECTION_REASONS = ('Currently unavailable', 'Work commitments', 'Mentorship capacity reached',
                     'Outside my area of expertise', 'Other')
METHODS = ('email', 'whatsapp', 'linkedin')


def validate_response(status, methods=(), **values):
    if status not in ('accepted', 'rejected'):
        raise ValueError('Choose a valid response.')
    data = {key: '' for key in ('acceptance_message', 'shared_methods', 'shared_email',
                               'shared_whatsapp', 'shared_linkedin', 'rejection_reason', 'rejection_message')}
    if status == 'rejected':
        data['rejection_reason'] = values.get('rejection_reason', '').strip()
        data['rejection_message'] = values.get('rejection_message', '').strip()
        if data['rejection_reason'] and data['rejection_reason'] not in REJECTION_REASONS:
            raise ValueError('Choose a valid decline reason.')
        message = data['rejection_message']
    else:
        selected = set(methods)
        if not selected or not selected.issubset(METHODS):
            raise ValueError('Select at least one valid communication method.')
        data['shared_methods'] = ','.join(method for method in METHODS if method in selected)
        for method in selected:
            key = 'shared_' + method
            value = values.get(key, '').strip()
            if not value:
                raise ValueError('Enter contact details for every selected communication method.')
            if method == 'email':
                identity('Mentor', value)
                # Conventional mailbox syntax; templates percent-encode mailto values.
                if not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}", value):
                    raise ValueError('Enter a valid email address.')
                local, domain = value.rsplit('@', 1)
                if (len(local) > 64 or local.startswith('.') or local.endswith('.') or '..' in local or
                        any(not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?', label)
                            for label in domain.split('.'))):
                    raise ValueError('Enter a valid email address.')
            elif method == 'whatsapp':
                if not re.fullmatch(r'\+[1-9][0-9 ()-]{6,24}', value):
                    raise ValueError('Use a WhatsApp number with country code, such as +91 9876543210.')
                value = '+' + re.sub(r'\D', '', value)
                if not 8 <= len(value[1:]) <= 15:
                    raise ValueError('WhatsApp numbers must contain 8 to 15 digits, including country code.')
            else:
                url_valid(value)
                parsed = urlsplit(value)
                if (len(value) > 500 or parsed.scheme != 'https' or
                        parsed.hostname not in ('linkedin.com', 'www.linkedin.com') or parsed.port or
                        not re.fullmatch(r'/in/[A-Za-z0-9_%~-]+/?', parsed.path) or parsed.query or parsed.fragment):
                    raise ValueError('Use a valid https://www.linkedin.com/in/ profile URL.')
            data[key] = value
        data['acceptance_message'] = values.get('acceptance_message', '').strip()
        message = data['acceptance_message']
    if len(message) > 1000:
        raise ValueError('Your response message must be at most 1,000 characters.')
    return data
