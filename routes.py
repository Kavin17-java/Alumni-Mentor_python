from datetime import date
from flask import render_template, request, redirect, flash, session, abort, jsonify, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from profiles import identity, password_valid, validate_section, raw_section, SECTIONS, public_profile
from mentorship import PURPOSES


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
        user = require_user()
        filters = {k: request.args.get(k,'').strip() for k in ('name','industry','expertise','company','job_role','department','graduation_year','interest')}
        try:
            year = int(filters['graduation_year']) if filters['graduation_year'] else None
            if year is not None and not 1950<=year<=date.today().year:
                raise ValueError('Invalid graduation year.')
            alumni = store.search_alumni(filters['industry'],filters['expertise'],filters['job_role'],year,
                                         name=filters['name'],company=filters['company'],department=filters['department'])
            matches = store.suggest_mentors(filters['interest'])
            available = {p['id'] for p in alumni}
            matches = [p for p in matches if p['id'] in available]
            if filters['interest']:
                matching = {p['id'] for p in matches}
                alumni = [p for p in alumni if p['id'] in matching]
        except ValueError:
            flash('Enter a valid graduation year.')
            alumni, matches = [], []
        statuses = {item['alumni_id']: item['status'] for item in store.list_requests(user['id'])} if user['role'] == 'student' else {}
        return render_template('directory.html',alumni=[public_profile(p) for p in alumni],
                               matches=[public_profile(p) for p in matches[:3]],filters=filters,request_statuses=statuses)

    @app.get('/alumni/<int:user_id>')
    def alumni_detail(user_id):
        viewer = require_user()
        section = request.args.get('section', 'overview')
        if section not in SECTIONS:
            abort(404)
        member = store.get_user(user_id)
        if not member or member['role'] != 'alumni' or (not member['active'] and viewer['role'] != 'admin'):
            abort(404)
        profile_data = store.get_profile(user_id) or {k: member[k] for k in ('id','name','active')}
        can_edit = viewer['role'] == 'admin' or viewer['id'] == user_id
        edit_url = f'/admin/alumni/{user_id}/edit' if viewer['role'] == 'admin' else '/profile'
        status = None
        if viewer['role'] == 'student':
            status = next((r['status'] for r in store.list_requests(viewer['id']) if r['alumni_id'] == user_id), None)
        return render_template('alumni_detail.html',profile=public_profile(profile_data),can_edit=can_edit,
                               edit_url=edit_url,request_status=status,section=section)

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
                return redirect('/profile?section=' + section + '#profile-sections')
            except ValueError as exc:
                flash(str(exc), 'error')
                profile_data.update(raw_section(request.form, section))
        return render_template('profile.html', profile=profile_data, section=section)

    @app.post('/requests/new')
    def new_request():
        user = require_user('student')
        async_request = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        try:
            alumni_id = int(request.form.get('alumni_id',''))
            message = request.form.get('message','').strip()
            if not 1<=len(message)<=500:
                raise ValueError('Message must be 1–500 characters.')
            purpose = request.form.get('purpose', '').strip()
            if purpose not in PURPOSES:
                raise ValueError('Choose a purpose of mentorship.')
            store.create_request(user['id'],alumni_id,message,purpose)
            if async_request:
                return jsonify(message='Mentoring request sent.',status='pending',alumni_id=alumni_id,requests_url=url_for('requests_page')),201
            flash('Mentoring request sent.')
        except ValueError as exc:
            if async_request:
                return jsonify(message='Could not send request: ' + str(exc)),400
            flash('Could not send request: ' + str(exc))
        return redirect('/requests')

    @app.get('/requests')
    def requests_page():
        user = require_user()
        if user['role'] == 'admin':
            return redirect('/admin/requests')
        items = store.list_requests(user['id'])
        profiles = {item['alumni_id']: public_profile(store.get_profile(item['alumni_id']) or
                    {'id': item['alumni_id'], 'name': item['alumni_name']}) for item in items}
        counts = {key: sum(item['status'] == key for item in items) for key in ('pending', 'accepted', 'rejected')}
        response = app.make_response(render_template('requests.html',requests=items,profiles=profiles,counts=counts))
        response.headers['Cache-Control'] = 'no-store'
        return response

    @app.post('/requests/<int:request_id>/status')
    def status(request_id):
        user = require_user('alumni')
        try:
            store.update_request_status(request_id,user['id'],request.form.get('status',''),
                methods=request.form.getlist('methods'),
                add_contacts=request.form.get('add_contacts') == '1',
                **{key: request.form.get(key, '') for key in ('shared_email', 'shared_whatsapp', 'shared_linkedin',
                    'acceptance_message', 'rejection_reason', 'rejection_message')})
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
