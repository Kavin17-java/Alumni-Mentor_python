from datetime import date
from flask import render_template, request, redirect, flash, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from profiles import identity, password_valid, validate_section, raw_section, SECTIONS


def register_routes(app, store):
    def require_user(role=None):
        user = store.get_user(session.get('user_id'))
        if not user or not user.get('active', 1) or session.get('session_version', 0) != user.get('session_version', 0) or (role and user['role'] != role):
            abort(403)
        return user

    @app.get('/')
    def home():
        return render_template('index.html')

    @app.route('/register', methods=['GET','POST'])
    def register():
        if request.method == 'POST':
            name = request.form.get('name','').strip()
            email = request.form.get('email','').strip().lower()
            password = request.form.get('password','')
            role = request.form.get('role','student')
            try:
                identity(name, email)
                password_valid(password)
                if role != 'student':
                    raise ValueError('Public registration is available to students only. Alumni accounts are created by administrators.')
                store.create_user(name,email,generate_password_hash(password),role)
                flash('Account created. Please log in.')
                return redirect('/login')
            except ValueError as exc:
                flash(str(exc))
        return render_template('register.html')

    @app.route('/login', methods=['GET','POST'])
    def login():
        if request.method == 'POST':
            user = store.get_user_by_email(request.form.get('email',''))
            if user and user.get('active', 1) and check_password_hash(user['password_hash'],request.form.get('password','')):
                session.clear()
                session['user_id'] = user['id']
                session['session_version'] = user.get('session_version', 0)
                return redirect({'alumni': '/profile', 'admin': '/admin/', 'student': '/directory'}[user['role']])
            flash('Invalid email or password.')
        return render_template('login.html')

    @app.post('/logout')
    def logout():
        session.clear()
        return redirect('/')

    @app.get('/directory')
    def directory():
        require_user('student')
        filters = {k: request.args.get(k,'').strip() for k in ('industry','expertise','job_role','graduation_year','interest')}
        try:
            year = int(filters['graduation_year']) if filters['graduation_year'] else None
            if year is not None and not 1950<=year<=date.today().year:
                raise ValueError('Invalid graduation year.')
            alumni = store.search_alumni(filters['industry'],filters['expertise'],filters['job_role'],year)
            matches = store.suggest_mentors(filters['interest'])
        except ValueError:
            flash('Enter a valid graduation year.')
            alumni, matches = [], []
        return render_template('directory.html',alumni=alumni,matches=matches,filters=filters)

    @app.route('/profile', methods=['GET','POST'])
    def profile():
        user = require_user('alumni')
        section = request.form.get('section', request.args.get('section', 'overview'))
        if section not in SECTIONS:
            abort(404)
        profile_data = store.get_profile(user['id']) or {'name': user['name'], 'email': user.get('email', '')}
        if request.method == 'POST':
            try:
                store.update_profile(user['id'], validate_section(request.form, section))
                flash('Profile saved.')
                return redirect('/profile?section=' + section)
            except ValueError as exc:
                flash(str(exc), 'error')
                profile_data.update(raw_section(request.form, section))
        return render_template('profile.html', profile=profile_data, section=section)

    @app.post('/requests/new')
    def new_request():
        user = require_user('student')
        try:
            alumni_id = int(request.form.get('alumni_id',''))
            message = request.form.get('message','').strip()
            if not 1<=len(message)<=500:
                raise ValueError('Message must be 1–500 characters.')
            store.create_request(user['id'],alumni_id,message)
            flash('Mentoring request sent.')
        except ValueError as exc:
            flash('Could not send request: ' + str(exc))
        return redirect('/requests')

    @app.get('/requests')
    def requests_page():
        user = require_user()
        return render_template('requests.html',requests=store.list_requests(user['id']))

    @app.post('/requests/<int:request_id>/status')
    def status(request_id):
        user = require_user('alumni')
        try:
            store.update_request_status(request_id,user['id'],request.form.get('status',''))
            flash('Request updated.')
        except ValueError as exc:
            flash(str(exc))
        return redirect('/requests')

    @app.get('/reports')
    def reports():
        require_user()
        return render_template('reports.html',report=store.participation_report())

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    def error_page(error):
        return render_template('error.html',message=error.description),error.code
