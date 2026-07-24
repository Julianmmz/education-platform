from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from ..models import Enrollment, Commission

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/roles')
@login_required
def roles():
    return render_template('profile/roles.html')


@profile_bp.route('/creditos')
@login_required
def creditos():
    return render_template('profile/creditos.html')


@profile_bp.route('/beneficios')
@login_required
def beneficios():
    return render_template('profile/beneficios.html')


@profile_bp.route('/contacto', methods=['GET', 'POST'])
@login_required
def contacto():
    if request.method == 'POST':
        flash('Tu mensaje fue enviado. Te responderemos pronto.', 'success')
        return redirect(url_for('profile.contacto'))
    return render_template('profile/contacto.html')


@profile_bp.route('/inscripcion')
@login_required
def inscripcion():
    return render_template('profile/inscripcion.html')


@profile_bp.route('/discord')
@login_required
def discord():
    enrollment = (
        Enrollment.query
        .filter_by(student_id=current_user.id, status='inscripto')
        .join(Commission)
        .first()
    )
    if enrollment and enrollment.commission.discord_url:
        from flask import redirect as flask_redirect
        return flask_redirect(enrollment.commission.discord_url)
    flash('No tenés un servidor de Discord asignado aún.', 'error')
    return redirect(url_for('courses.dashboard'))
