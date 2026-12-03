"""Synthetic demonstration identities and shared professional profile content."""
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
    'Technology': ('Meridian Software Systems', 'Chennai, India', 'Information Technology',
        'software engineering', 'builds accessible web services and dependable developer tools', 'Git, Docker, VS Code',
        ['Technical skills', 'Interview preparation', 'Placement preparation']),
    'Finance': ('Harbour Financial Services', 'Mumbai, India', 'Information Technology',
        'financial analytics', 'translates financial data into understandable reports and careful business decisions', 'Excel, Power BI, SQL',
        ['Career guidance', 'Internship preparation', 'Financial analytics']),
    'Healthcare': ('CareBridge Health Technologies', 'Bengaluru, India', 'Electronics and Communication',
        'healthcare technology', 'connects reliable engineering with practical healthcare research', 'Python, SQL, Figma',
        ['Higher studies', 'Research preparation', 'Technical skills']),
    'Management': ('Bridgeway Consulting', 'Hyderabad, India', 'Information Technology',
        'product delivery', 'helps multidisciplinary teams turn a shared plan into useful products', 'Jira, Notion, Excel',
        ['Entrepreneurship', 'Career guidance', 'Placement preparation']),
    'Data Science': ('Atlas Analytics', 'Pune, India', 'Computer Science',
        'applied data science', 'explores data, evaluates models and explains analytical findings clearly', 'Jupyter, pandas, Git',
        ['Technical skills', 'Higher studies', 'Interview preparation']),
    'Cybersecurity': ('Sentinel Networks', 'Chennai, India', 'Computer Science',
        'security engineering', 'helps teams investigate risk and build security into everyday systems', 'Linux, Wireshark, Git',
        ['Technical skills', 'Internship preparation', 'Security career guidance']),
}

PROJECTS = {
    'Technology': ('Service Reliability Dashboard', 'Tracks service health and deployment outcomes so engineering teams can investigate incidents and improve release reliability.', 'Cloud Application Development', 'Meridian Engineering Academy'),
    'Finance': ('Financial Planning Dashboard', 'Combines monthly revenue, expenses and cash-flow forecasts to support budgeting and investment reviews.', 'Financial Modeling and Valuation', 'Harbour Learning Centre'),
    'Healthcare': ('Clinical Operations Dashboard', 'Brings together appointment and equipment-availability data to help care teams identify delays and plan resources.', 'Health Data Governance', 'CareBridge Learning Centre'),
    'Management': ('Delivery Planning Workspace', 'Organizes milestones, team capacity and delivery risks in a shared workspace for cross-functional project teams.', 'Agile Project Delivery', 'Bridgeway Academy'),
    'Data Science': ('Demand Forecasting Pipeline', 'Evaluates seasonal demand patterns, validates forecasts and presents planning recommendations through interactive reports.', 'Applied Machine Learning', 'Atlas Learning Centre'),
    'Cybersecurity': ('Security Incident Triage Toolkit', 'Correlates system alerts, records investigation steps and helps analysts prioritize incidents using consistent response playbooks.', 'Security Operations and Incident Response', 'Sentinel Training Academy'),
}


def professional_example(record):
    """Return professional fields for synthetic identities; README carries the disclaimer."""
    name, email, industry, expertise, designation, year, _ = record
    company, location, department, focus, activity, tools, areas = THEMES[industry]
    skills = [skill.strip() for skill in expertise.split(',')]
    current_year = date.today().year
    progression_year = min(year + 1, current_year)
    first_name = name.split()[0]
    article = 'an' if designation[0].lower() in 'aeiou' else 'a'
    project, project_description, certification, issuer = PROJECTS[industry]
    resource = 'https://example.com/demo/' + email.split('@')[0]
    return {
        'industry': industry, 'expertise': expertise, 'job_role': designation, 'graduation_year': year,
        'company': company, 'department': department, 'university': 'Shiv Nadar University Chennai', 'degree': 'B.Tech',
        'biography': f'{name} is {article} {designation.lower()} at {company} who {activity}. Their work brings together {expertise.lower()} and close collaboration with colleagues. They mentor students on career choices, practical projects and preparation for their first professional role.',
        'career_summary': f'After graduating in {year}, {first_name} joined a project delivery team before specializing in {focus}. As {article} {designation.lower()}, they contribute to project delivery, review team practices and support early-career colleagues.',
        'qualifications': f'Completed professional development in {focus}, including workshops on documentation, quality assurance and collaborative problem solving.',
        'education_accomplishments': f'Presented a capstone project involving {skills[0].lower()} and supported a student peer-learning group.',
        'location': location, 'experience_years': max(0, current_year - year), 'skills': skills, 'tools': tools,
        'current_start_year': progression_year, 'work_location': location,
        'current_description': f'Contributes to {focus} projects, reviews practical solutions with colleagues and documents reusable approaches. Regularly helps early-career teammates connect technical decisions with the needs of their users.',
        'work_experience': [{'company': company, 'designation': 'Graduate Trainee',
            'start_year': str(year), 'end_year': str(progression_year), 'location': location,
            'description': f'Contributed to client delivery using {skills[0]}, documented team workflows and worked with senior colleagues to review solutions before release.'}],
        'certifications': [{'title': certification, 'issuer': issuer,
            'year': str(progression_year), 'description': f'Completed practical assessments in {focus}, covering implementation, quality checks and professional standards.',
            'url': resource + '/credential'}],
        'achievements': [{'title': focus.title() + ' Knowledge Sharing Award', 'year': str(min(year + 2, current_year)),
            'description': f'Recognized for organizing hands-on sessions in {skills[0]} and creating onboarding resources adopted by the team.'}],
        'projects': [{'title': f"{first_name}'s {project}", 'description': project_description,
            'technologies': ', '.join(skills), 'url': resource + '/project'}],
        'mentorship_areas': areas, 'portfolio': resource + '/portfolio',
        'links': [{'title': 'Professional learning resources', 'url': resource + '/resources'}],
    }
