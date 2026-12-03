"""Populate a demo database with fictional student and alumni accounts."""
import os
from pathlib import Path
from datetime import date
from werkzeug.security import generate_password_hash
from db import SQLiteStore


def seed():
    store = SQLiteStore(os.environ.get('DATABASE_PATH', str(Path(__file__).parent / 'instance' / 'alumni.db')))
    store.init_db()
    students = [
        ('Arjun Kumar', 'student@example.com'),
        ('Ananya Iyer', 'ananya@example.com'),
        ('Arjun Narayanan', 'arjun@example.com'),
        ('Meera Nair', 'meera@example.com'),
        ('Vikram Rao', 'vikram@example.com'),
    ]
    # Name, email, industry, expertise, job role, graduation year, consent
    alumni = [
        ('Asha Kumar', 'asha@example.com', 'Technology', 'Python, Web development', 'Software Engineer', 2022, 1),
        ('Ravi Krishnan', 'ravi@example.com', 'Finance', 'Data analysis, Excel', 'Analyst', 2023, 1),
        ('Priya Menon', 'private@example.com', 'Technology', 'Python', 'Developer', 2021, 0),
        ('Nisha Reddy', 'nisha@example.com', 'Technology', 'Java, Cloud computing', 'Cloud Engineer', 2020, 1),
        ('Karthik Srinivasan', 'karthik@example.com', 'Technology', 'JavaScript, Web development', 'Frontend Developer', 2024, 1),
        ('Priya Sharma', 'priya@example.com', 'Finance', 'Accounting, Excel', 'Financial Consultant', 2021, 1),
        ('Rahul Verma', 'rahul@example.com', 'Finance', 'Banking, Risk analysis', 'Risk Analyst', 2019, 1),
        ('Divya Raman', 'divya@example.com', 'Healthcare', 'Health informatics, Data analysis', 'Health Data Analyst', 2022, 1),
        ('Sanjay Patel', 'sanjay@example.com', 'Healthcare', 'Biomedical engineering, Medical devices', 'Biomedical Engineer', 2020, 1),
        ('Kavya Suresh', 'kavya@example.com', 'Management', 'Leadership, Project management', 'Project Manager', 2018, 1),
        ('Aditya Mehta', 'aditya@example.com', 'Management', 'Marketing, Communication', 'Marketing Associate', 2023, 1),
        ('Ishita Shah', 'ishita@example.com', 'Data Science', 'Python, Machine learning, SQL', 'Data Scientist', 2024, 1),
        ('Varun Rajan', 'varun@example.com', 'Data Science', 'SQL, Data visualization, Statistics', 'Data Analyst', 2022, 1),
        ('Neha Gupta', 'neha@example.com', 'Cybersecurity', 'Network security, Linux', 'Security Analyst', 2021, 1),
        ('Rohan Das', 'rohan@example.com', 'Cybersecurity', 'Cloud security, Risk assessment', 'Security Engineer', 2023, 1),
    ]
    created_ids = set()
    for name, email in students:
        if store.get_user_by_email(email) is None:
            created_ids.add(store.create_user(name, email, generate_password_hash('DemoPass123'), 'student'))

    for name, email, industry, expertise, job, year, consent in alumni:
        if store.get_user_by_email(email) is not None:
            continue
        user_id = store.create_user(name, email, generate_password_hash('DemoPass123'), 'alumni')
        created_ids.add(user_id)
        store.save_profile(user_id, industry, expertise, job, year, consent)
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
        store.update_profile(user_id, {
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
        })

    # Leave the main demo student's account free for a live request demonstration.
    requests = [
        ('ananya', 'asha', 'How can I begin learning Python?', 'accepted'),
        ('ananya', 'nisha', 'Can you guide me on cloud computing?', 'pending'),
        ('ananya', 'ishita', 'How do I start a machine learning project?', 'rejected'),
        ('arjun', 'ravi', 'I would like advice about finance careers.', 'accepted'),
        ('arjun', 'rahul', 'How can I prepare for a banking role?', 'pending'),
        ('arjun', 'neha', 'Can you suggest a cybersecurity learning path?', 'pending'),
        ('meera', 'divya', 'I am interested in healthcare analytics.', 'accepted'),
        ('meera', 'kavya', 'Can you share project management tips?', 'rejected'),
        ('vikram', 'varun', 'I need guidance on SQL and data analysis.', 'pending'),
        ('vikram', 'rohan', 'How can I learn cloud security?', 'rejected'),
    ]
    for student, mentor, message, status in requests:
        student_id = store.get_user_by_email(student + '@example.com')['id']
        alumni_id = store.get_user_by_email(mentor + '@example.com')['id']
        if student_id not in created_ids or alumni_id not in created_ids:
            continue
        profile = store.get_profile(alumni_id)
        if not profile or not profile['active']:
            continue
        if any(r['alumni_id'] == alumni_id for r in store.list_requests(student_id)):
            continue
        request_id = store.create_request(student_id, alumni_id, message)
        if status != 'pending':
            store.update_request_status(request_id, alumni_id, status)

    print('Fictional demo accounts ready. Password: DemoPass123')
    print(store.participation_report())


if __name__ == '__main__':
    seed()
