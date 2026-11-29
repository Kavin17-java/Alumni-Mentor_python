"""Populate a demo database with fictional student and alumni accounts."""
import os
from pathlib import Path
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
    for name, email in students:
        if store.get_user_by_email(email) is None:
            store.create_user(name, email, generate_password_hash('DemoPass123'), 'student')

    for name, email, industry, expertise, job, year, consent in alumni:
        if store.get_user_by_email(email) is None:
            store.create_user(name, email, generate_password_hash('DemoPass123'), 'alumni')
        user = store.get_user_by_email(email)
        if store.get_profile(user['id']) is None:
            store.save_profile(user['id'], industry, expertise, job, year, consent)

    # Rename only the original fictional accounts, preserving IDs, passwords and requests.
    with store.connection() as conn:
        conn.executemany(
            "UPDATE users SET name=? WHERE email=? AND name=?",
            [
                ('Arjun Kumar', 'student@example.com', 'Demo Student'),
                ('Ananya Iyer', 'ananya@example.com', 'Ananya Demo'),
                ('Arjun Narayanan', 'arjun@example.com', 'Arjun Demo'),
                ('Meera Nair', 'meera@example.com', 'Meera Demo'),
                ('Vikram Rao', 'vikram@example.com', 'Vikram Demo'),
                ('Ravi Krishnan', 'ravi@example.com', 'Ravi Demo'),
                ('Priya Menon', 'private@example.com', 'Private Demo'),
                ('Nisha Reddy', 'nisha@example.com', 'Nisha Demo'),
                ('Karthik Srinivasan', 'karthik@example.com', 'Karthik Demo'),
                ('Priya Sharma', 'priya@example.com', 'Priya Demo'),
                ('Rahul Verma', 'rahul@example.com', 'Rahul Demo'),
                ('Divya Raman', 'divya@example.com', 'Divya Demo'),
                ('Sanjay Patel', 'sanjay@example.com', 'Sanjay Demo'),
                ('Kavya Suresh', 'kavya@example.com', 'Kavya Demo'),
                ('Aditya Mehta', 'aditya@example.com', 'Aditya Demo'),
                ('Ishita Shah', 'ishita@example.com', 'Ishita Demo'),
                ('Varun Rajan', 'varun@example.com', 'Varun Demo'),
                ('Neha Gupta', 'neha@example.com', 'Neha Demo'),
                ('Rohan Das', 'rohan@example.com', 'Rohan Demo'),
            ],
        )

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
        profile = store.get_profile(alumni_id)
        if not profile or not profile['consent']:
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
