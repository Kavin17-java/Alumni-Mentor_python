"""Explicit fictional seed identities and professional examples for the opt-in enhancer."""
from datetime import date

# These identities match seed.py / seed_expanded.py, including their historic names.
# Email alone is deliberately insufficient to recognize an existing demo account.
SEED_ALUMNI = [
    ('Asha Kumar', 'asha@example.com', 'Technology', 'Python, Web development', 'Software Engineer', 2022, ''),
    ('Ravi Krishnan', 'ravi@example.com', 'Finance', 'Data analysis, Excel', 'Analyst', 2023, 'Ravi Demo'),
    ('Priya Menon', 'private@example.com', 'Technology', 'Python', 'Developer', 2021, 'Private Demo'),
    ('Nisha Reddy', 'nisha@example.com', 'Technology', 'Java, Cloud computing', 'Cloud Engineer', 2020, 'Nisha Demo'),
    ('Karthik Srinivasan', 'karthik@example.com', 'Technology', 'JavaScript, Web development', 'Frontend Developer', 2024, 'Karthik Demo'),
    ('Priya Sharma', 'priya@example.com', 'Finance', 'Accounting, Excel', 'Financial Consultant', 2021, 'Priya Demo'),
    ('Rahul Verma', 'rahul@example.com', 'Finance', 'Banking, Risk analysis', 'Risk Analyst', 2019, 'Rahul Demo'),
    ('Divya Raman', 'divya@example.com', 'Healthcare', 'Health informatics, Data analysis', 'Health Data Analyst', 2022, 'Divya Demo'),
    ('Sanjay Patel', 'sanjay@example.com', 'Healthcare', 'Biomedical engineering, Medical devices', 'Biomedical Engineer', 2020, 'Sanjay Demo'),
    ('Kavya Suresh', 'kavya@example.com', 'Management', 'Leadership, Project management', 'Project Manager', 2018, 'Kavya Demo'),
    ('Aditya Mehta', 'aditya@example.com', 'Management', 'Marketing, Communication', 'Marketing Associate', 2023, 'Aditya Demo'),
    ('Ishita Shah', 'ishita@example.com', 'Data Science', 'Python, Machine learning, SQL', 'Data Scientist', 2024, 'Ishita Demo'),
    ('Varun Rajan', 'varun@example.com', 'Data Science', 'SQL, Data visualization, Statistics', 'Data Analyst', 2022, 'Varun Demo'),
    ('Neha Gupta', 'neha@example.com', 'Cybersecurity', 'Network security, Linux', 'Security Analyst', 2021, 'Neha Demo'),
    ('Rohan Das', 'rohan@example.com', 'Cybersecurity', 'Cloud security, Risk assessment', 'Security Engineer', 2023, 'Rohan Demo'),
]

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


def professional_example(record):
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
