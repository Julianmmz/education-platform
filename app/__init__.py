from flask import Flask
from flask_login import LoginManager
from .models import db, User
from config import Config


MONTHS_ES = ['', 'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
             'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
DAYS_ES = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']


def fmt_date_es(d):
    """Format a date as '4 de marzo de 2026' (cross-platform)."""
    if not d:
        return '—'
    return f'{d.day} de {MONTHS_ES[d.month]} de {d.year}'


def fmt_date_short(d):
    """Format as 'd/mm/YYYY'."""
    if not d:
        return '—'
    return f'{d.day}/{d.month:02d}/{d.year}'


def fmt_datetime_es(dt):
    """Format as 'miércoles 24 de junio, 19:00'."""
    if not dt:
        return '—'
    day_name = DAYS_ES[dt.weekday()]
    return f'{day_name} {dt.day} de {MONTHS_ES[dt.month]}, {dt.strftime("%H:%M")}'


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.jinja_env.filters['date_es'] = fmt_date_es
    app.jinja_env.filters['date_short'] = fmt_date_short
    app.jinja_env.filters['datetime_es'] = fmt_datetime_es

    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Iniciá sesión para continuar.'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from .routes.auth import auth_bp
    from .routes.courses import courses_bp
    from .routes.materials import materials_bp
    from .routes.classes import classes_bp
    from .routes.profile import profile_bp
    from .routes.repo import repo_bp
    from .routes.admin import admin_bp
    from .routes.teacher_panel import teacher_bp
    from .routes.assistant import assistant_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(materials_bp)
    app.register_blueprint(classes_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(repo_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(teacher_bp)
    app.register_blueprint(assistant_bp)

    return app
