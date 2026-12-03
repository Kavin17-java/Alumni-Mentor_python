"""Read-only fingerprints of prior generated values; never used for new profiles."""
from datetime import date

THEMES = {
    'Technology': ('Example Meridian Software', 'Chennai, India', 'Information Technology',
        'software engineering', 'builds accessible web services and dependable developer tools', 'Git, Docker, VS Code',
        ['Technical skills', 'Interview preparation', 'Placement preparation']),
    'Finance': ('Example Harbour Analytics', 'Mumbai, India', 'Information Technology',
        'financial analytics', 'translates financial data into understandable reports and careful business decisions', 'Excel, Power BI, SQL',
        ['Career guidance', 'Internship preparation', 'Financial analytics']),
    'Healthcare': ('Example Care Research Studio', 'Bengaluru, India', 'Electronics and Communication',
        'healthcare technology', 'connects reliable engineering with practical healthcare research', 'Python, SQL, Figma',
        ['Higher studies', 'Research preparation', 'Technical skills']),
    'Management': ('Example Bridge Consulting', 'Hyderabad, India', 'Information Technology',
        'product delivery', 'helps multidisciplinary teams turn a shared plan into useful products', 'Jira, Notion, Excel',
        ['Entrepreneurship', 'Career guidance', 'Placement preparation']),
    'Data Science': ('Example Atlas Data Lab', 'Pune, India', 'Computer Science',
        'applied data science', 'explores data, evaluates models and explains analytical findings clearly', 'Jupyter, pandas, Git',
        ['Technical skills', 'Higher studies', 'Interview preparation']),
    'Cybersecurity': ('Example Sentinel Engineering', 'Chennai, India', 'Computer Science',
        'security engineering', 'helps teams investigate risk and build security into everyday systems', 'Linux, Wireshark, Git',
        ['Technical skills', 'Internship preparation', 'Security career guidance']),
}


def legacy_professional_example(record):
    """Return only professional fields; every example is explicitly fictional."""
    name, email, industry, expertise, designation, year, _ = record
    company, location, department, focus, activity, tools, areas = THEMES[industry]
    skills = [skill.strip() for skill in expertise.split(',')]
    current_year = date.today().year
    progression_year = min(year + 1, current_year)
    first_name = name.split()[0]
    project = f'{first_name}’s {focus.title()} Learning Toolkit'
    resource = 'https://example.com/demo/' + email.split('@')[0]
    return {
        'industry': industry, 'expertise': expertise, 'job_role': designation, 'graduation_year': year,
        'company': company, 'department': department, 'university': 'Shiv Nadar University Chennai', 'degree': 'B.Tech',
        'biography': f'{name} is a fictional demonstration alumnus who {activity}. Their work brings together {expertise.lower()} and thoughtful collaboration. They enjoy helping students explore career choices, prepare practical projects and approach their first professional role with confidence.',
        'career_summary': f'After graduating in {year}, {first_name} joined a graduate development team before moving into {focus}. Now a {designation.lower()} at {company}, they share practical lessons from projects and peer mentoring. All career details here are fictional demonstration information.',
        'qualifications': f'Completed a fictional professional development programme in {focus}, with workshops on documentation and collaborative problem solving.',
        'education_accomplishments': f'Presented a capstone project involving {skills[0].lower()} and supported a student peer-learning group.',
        'location': location, 'experience_years': max(0, current_year - year), 'skills': skills, 'tools': tools,
        'current_start_year': progression_year, 'work_location': location,
        'current_description': f'Contributes to {focus} projects, reviews practical solutions with colleagues and documents reusable approaches. Regularly helps early-career teammates connect technical decisions with the needs of their users.',
        'work_experience': [{'company': f'Example {industry} Graduate Studio', 'designation': 'Graduate Trainee',
            'start_year': str(year), 'end_year': str(progression_year), 'location': location,
            'description': f'Completed a fictional graduate placement focused on {skills[0].lower()}, team-based delivery and professional communication.'}],
        'certifications': [{'title': focus.title() + ' Foundations', 'issuer': 'Example Professional Academy (fictional)',
            'year': str(progression_year), 'description': f'A fictional qualification covering practical {focus} methods and professional ethics.',
            'url': resource + '/credential'}],
        'achievements': [{'title': focus.title() + ' Knowledge Sharing Award', 'year': str(min(year + 2, current_year)),
            'description': f'Fictional recognition for organizing hands-on sessions in {skills[0].lower()} and supporting graduate colleagues.'}],
        'projects': [{'title': project, 'description': f'A fictional learning resource with worked examples in {focus}, a small demonstration application and a guide for student project teams.',
            'technologies': ', '.join(skills), 'url': resource + '/project'}],
        'mentorship_areas': areas, 'portfolio': resource + '/portfolio',
        'links': [{'title': 'Fictional professional learning resources', 'url': resource + '/resources'}],
    }


def legacy_expanded_profile(record):
    name, email, industry, expertise, job, year, _ = record
    skills = [skill.strip() for skill in expertise.split(',')]
    specialisms = {
        'Technology': ('Product engineering', 'Builds reliable web platforms and enjoys making complex technical ideas approachable.', 'Git, Docker, VS Code'),
        'Finance': ('Financial analytics', 'Turns financial information into clear, practical decisions for growing teams.', 'Excel, Power BI, SQL'),
        'Healthcare': ('Healthcare technology', 'Connects technology and healthcare through thoughtful, evidence-led digital solutions.', 'Python, SQL, Figma'),
        'Management': ('People and delivery', 'Helps collaborative teams plan meaningful work and deliver useful products.', 'Jira, Notion, Excel'),
        'Data Science': ('Applied data science', 'Develops useful analytical models and communicates the story behind the data.', 'Jupyter, pandas, Git'),
        'Cybersecurity': ('Security engineering', 'Helps teams understand risk and build security into their everyday engineering work.', 'Linux, Wireshark, Git'),
    }
    focus, summary, tools = specialisms[industry]
    years = max(0, date.today().year - year)
    return {
        'company': 'Example ' + industry + ' Labs',
        'department': 'Information Technology' if industry != 'Management' else 'Business Studies',
        'university': 'Shiv Nadar University Chennai', 'degree': 'B.Tech',
        'qualifications': 'Completed a fictional professional development programme in ' + focus.lower() + '.',
        'education_accomplishments': 'Built an interdisciplinary capstone project and volunteered as a peer learning mentor.',
        'location': 'Chennai, India', 'experience_years': years,
        'biography': f"{name} is a fictional demonstration alumnus working in {industry.lower()}. {summary} They enjoy helping students connect classroom learning with real professional challenges, prepare for interviews, and choose a career direction with confidence.",
        'career_summary': f"Started as a graduate trainee, developed hands-on experience in {focus.lower()}, and now works as a {job.lower()} at Example {industry} Labs. All organizations and accomplishments in this profile are fictional demonstration data.",
        'skills': skills, 'tools': tools,
        'current_start_year': min(year + 1, date.today().year),
        'work_location': 'Chennai, India',
        'current_description': f"Collaborates with a small team on {focus.lower()} projects. Contributes to practical delivery, documents decisions, and supports early-career colleagues through shared learning sessions.",
        'mentorship_areas': ['Career guidance', 'Interview preparation', 'Technical skills' if industry != 'Management' else 'Entrepreneurship', 'Internship preparation'],
        'certifications': [{'title': 'Professional Foundations in ' + focus, 'issuer': 'Example Learning Institute (fictional)', 'year': str(min(year + 1, date.today().year)), 'description': 'A fictional certificate covering practical methods, collaborative problem solving and professional ethics.', 'url': 'https://example.com/demo/credential'}],
        'achievements': [{'title': 'Community Knowledge Sharing Award', 'description': 'Fictional recognition for organizing peer learning workshops and mentoring junior colleagues.', 'year': str(min(year + 2, date.today().year))}],
        'projects': [{'title': focus + ' Learning Toolkit', 'description': 'A fictional project that brings together practical examples, a guided learning path and reusable resources for students.', 'technologies': ', '.join(skills[:2]), 'url': 'https://example.com/demo/project'}],
        'work_experience': [
            {'company': 'Example Graduate Studio (fictional)', 'designation': 'Graduate Trainee', 'start_year': str(year), 'end_year': str(min(year + 1, date.today().year)), 'location': 'Chennai, India', 'description': 'Contributed to a cross-functional graduate project, learned professional workflows and documented reusable solutions.'},
        ],
        'portfolio': 'https://example.com/demo/portfolio',
        'links': [{'title': 'Fictional learning resources', 'url': 'https://example.com/demo/resources'}],
    }
