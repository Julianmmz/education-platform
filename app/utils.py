from functools import wraps
from flask import abort, redirect, url_for, flash
from flask_login import current_user


def role_required(*roles):
    """Decorator: restrict route to users with one of the given roles."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
            if current_user.role not in roles:
                flash('No tenés permiso para acceder a esa página.', 'error')
                return redirect(url_for('courses.dashboard'))
            return f(*args, **kwargs)
        return decorated
    return decorator
