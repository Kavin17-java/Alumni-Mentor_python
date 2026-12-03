"""Admin-only routes; all authorization is enforced before blueprint dispatch."""
import csv
import io
from flask import Blueprint, abort, flash, redirect, render_template, request, session, Response
from werkzeug.security import generate_password_hash, check_password_hash
from profiles import SECTIONS, validate_section, raw_section, password_valid


def register_admin(app, store):
    admin = Blueprint('admin', __name__, url_prefix='/admin')

    @admin.before_request
    def authorize():
        user = store.get_user(session.get('user_id'))
        if not user or user['role'] != 'admin' or not user['active'] or session.get('session_version') != user['session_version']:
            abort(403)

    def alumni_or_404(user_id):
        user = store.get_user(user_id)
        if not user or user['role'] != 'alumni':
            abort(404)
        return user

    @admin.get('/')
    def overview():
        return render_template('admin/overview.html', page='overview', report=store.admin_analytics(),
                               recent_alumni=store.manage_users('alumni')[:5], activity=store.monitor_requests()[:5])

    @admin.get('/alumni')
    def alumni():
        return render_template('admin/users.html', page='alumni', role='alumni', users=store.manage_users('alumni', request.args), filters=request.args)

    @admin.route('/alumni/add', methods=['GET', 'POST'])
    def add_alumni():
        data = {'university': 'Shiv Nadar University Chennai'}
        if request.method == 'POST':
            # Keep every non-secret entry after validation errors.
            for section in SECTIONS:
                data.update(raw_section(request.form, section))
            try:
                password = request.form.get('password', '')
                password_valid(password)
                if password != request.form.get('confirm_password', ''):
                    raise ValueError('Passwords do not match.')
                validated = {}
                for section in SECTIONS:
                    validated.update(validate_section(request.form, section))
                user_id = store.create_alumni(validated, generate_password_hash(password))
                flash('Alumni account created and added to the directory.', 'success')
                return redirect(f'/admin/alumni/{user_id}')
            except ValueError as exc:
                flash(str(exc), 'error')
        return render_template('admin/alumni_form.html', page='add', profile=data)

    @admin.get('/alumni/<int:user_id>')
    def view_alumni(user_id):
        user = alumni_or_404(user_id)
        return render_template('admin/alumni_view.html', page='alumni', profile=store.get_profile(user_id) or user)

    @admin.route('/alumni/<int:user_id>/edit', methods=['GET', 'POST'])
    def edit_alumni(user_id):
        user = alumni_or_404(user_id)
        section = request.form.get('section', request.args.get('section', 'overview'))
        if section not in SECTIONS:
            abort(404)
        profile = store.get_profile(user_id) or {k: user[k] for k in ('id', 'name', 'email', 'active')}
        if request.method == 'POST':
            try:
                store.update_profile(user_id, validate_section(request.form, section))
                flash('Profile section saved.', 'success')
                return redirect(f'/admin/alumni/{user_id}/edit?section={section}#profile-sections')
            except ValueError as exc:
                flash(str(exc), 'error')
                profile.update(raw_section(request.form, section))
        return render_template('admin/alumni_edit.html', page='alumni', profile=profile, section=section)

    @admin.get('/students')
    def students():
        return render_template('admin/users.html', page='students', role='student', users=store.manage_users('student', request.args), filters=request.args)

    def managed_user(user_id):
        user = store.get_user(user_id)
        if not user or user['role'] not in ('student', 'alumni'):
            abort(404)
        return user

    @admin.post('/users/<int:user_id>/status')
    def account_status(user_id):
        user = managed_user(user_id)
        try:
            value = request.form.get('active', '')
            if value not in ('0', '1'):
                raise ValueError('Choose a valid account status.')
            store.set_active(user_id, int(value))
            flash('Account activated.' if value == '1' else 'Account deactivated. Existing requests are preserved.', 'success')
        except ValueError as exc:
            flash(str(exc), 'error')
        return redirect('/admin/alumni' if user['role'] == 'alumni' else '/admin/students')

    @admin.route('/users/<int:user_id>/password', methods=['GET', 'POST'])
    def reset_password(user_id):
        user = managed_user(user_id)
        if request.method == 'POST':
            try:
                password = request.form.get('password', '')
                password_valid(password)
                if password != request.form.get('confirm_password', ''):
                    raise ValueError('Passwords do not match.')
                store.reset_password(user_id, generate_password_hash(password))
                flash('Password reset. Previous sessions have been signed out.', 'success')
                return redirect('/admin/alumni' if user['role'] == 'alumni' else '/admin/students')
            except ValueError as exc:
                flash(str(exc), 'error')
        safe_user = {key: user[key] for key in ('id', 'name', 'email', 'role')}
        return render_template('admin/password.html', page='alumni' if user['role'] == 'alumni' else 'students', target=safe_user)

    @admin.get('/requests')
    def requests():
        return render_template('admin/requests.html', page='requests', requests=store.monitor_requests(request.args.get('status', ''), request.args.get('q', '')), filters=request.args)

    @admin.get('/reports')
    def reports():
        return render_template('admin/reports.html', page='reports', report=store.admin_analytics())

    @admin.get('/reports/export.csv')
    def export():
        report = store.admin_analytics()
        output = io.StringIO(newline='')
        writer = csv.writer(output)
        writer.writerow(['Category', 'Group', 'Count'])
        # Aggregate participation only: no names, emails, messages or credentials.
        for key in ('student_total', 'alumni_total', 'student_active', 'student_inactive', 'alumni_active', 'alumni_inactive', 'total_requests', 'pending', 'accepted', 'rejected'):
            writer.writerow(['Participation', key, report[key]])
        for key in ('industries', 'batches'):
            for row in report[key]:
                label = str(row['label'])
                if label.lstrip().startswith(('=', '+', '-', '@')) or label.startswith(('\t', '\r', '\n')):
                    label = "'" + label
                writer.writerow([key, label, row['count']])
        return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=participation.csv'})

    @admin.route('/settings', methods=['GET', 'POST'])
    def settings():
        if request.method == 'POST':
            try:
                user = store.get_user(session['user_id'])
                if not check_password_hash(user['password_hash'], request.form.get('current_password', '')):
                    raise ValueError('Current password is incorrect.')
                password = request.form.get('password', '')
                password_valid(password)
                if password != request.form.get('confirm_password', ''):
                    raise ValueError('Passwords do not match.')
                store.reset_password(user['id'], generate_password_hash(password))
                session.clear()
                flash('Password changed. Please sign in again.', 'success')
                return redirect('/login')
            except ValueError as exc:
                flash(str(exc), 'error')
        return render_template('admin/settings.html', page='settings')

    app.register_blueprint(admin)
