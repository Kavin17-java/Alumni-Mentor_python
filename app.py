import os
import secrets
from pathlib import Path
from flask import Flask, session, request, abort
from db import SQLiteStore
from routes import register_routes
from admin import register_admin
import click
from werkzeug.security import generate_password_hash
from profiles import identity, password_valid, SECTIONS, COLLECTIONS, MENTORSHIP_AREAS
from mentorship import PURPOSES, REJECTION_REASONS


def create_app(config=None, store=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get('SECRET_KEY') or secrets.token_hex(32),
                      DATABASE_PATH=os.environ.get('DATABASE_PATH', str(Path(app.instance_path) / 'alumni.db')),
                      CSRF_ENABLED=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
                      SESSION_COOKIE_SECURE=os.environ.get('SESSION_COOKIE_SECURE', '').lower() == 'true',
                      MAX_CONTENT_LENGTH=1024 * 1024)
    if config:
        app.config.update(config)
    if store is None:
        store = SQLiteStore(app.config['DATABASE_PATH'])
    store.init_db()
    app.extensions['store'] = store

    @app.context_processor
    def common_context():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_hex(24)
        user = store.get_user(session.get('user_id')) if session.get('user_id') else None
        valid = user and user.get('active', 1) and session.get('session_version', 0) == user.get('session_version', 0)
        safe_user = {k: user[k] for k in ('id', 'name', 'role')} if valid else None
        return {'csrf_token': session['csrf_token'], 'current_user': safe_user,
                'sections': SECTIONS, 'collections': COLLECTIONS, 'mentorship_areas': MENTORSHIP_AREAS,
                'mentorship_purposes': PURPOSES, 'rejection_reasons': REJECTION_REASONS}

    @app.before_request
    def verify_csrf():
        if request.method == 'POST' and app.config['CSRF_ENABLED']:
            token = session.get('csrf_token', '')
            if not token or not secrets.compare_digest(token.encode('utf-8'), request.form.get('csrf_token', '').encode('utf-8')):
                abort(400)

    register_routes(app, store)
    register_admin(app, store)

    @app.cli.command('init-db')
    def init_db_command():
        """Apply the non-destructive, repeatable migration."""
        store.init_db()
        click.echo('Database is up to date. Existing records preserved.')

    @app.cli.command('create-admin')
    @click.option('--email', prompt=True, envvar='ADMIN_EMAIL')
    @click.option('--name', prompt=True, envvar='ADMIN_NAME')
    @click.option('--if-missing', is_flag=True, help='Keep an existing admin unchanged; safe to run at every startup.')
    def create_admin_command(email, name, if_missing):
        """Create an admin; password comes from a hidden prompt or ADMIN_PASSWORD."""
        if if_missing:
            existing = store.get_user_by_email(email)
            if existing:
                if existing['role'] != 'admin':
                    raise click.ClickException('This email belongs to a non-admin account. Choose a different ADMIN_EMAIL.')
                click.echo('Administrator already exists. Existing account unchanged.')
                return
        password = os.environ.get('ADMIN_PASSWORD')
        if password is None:
            password = click.prompt('Password', hide_input=True, confirmation_prompt=True)
        try:
            identity(name, email)
            password_valid(password)
            store.create_user(name, email, generate_password_hash(password), 'admin')
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
        click.echo('Administrator created. Sign in at /login.')
    return app


app = create_app()
if __name__ == '__main__':
    app.run()
