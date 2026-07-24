from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from datetime import datetime
from ..utils import role_required
from ..models import db, Commission, ClassSession, Enrollment

assistant_bp = Blueprint('assistant', __name__, url_prefix='/assistant')


def _parse_date(s):
    try:
        return datetime.strptime(s, '%Y-%m-%d').date() if s else None
    except ValueError:
        return None


@assistant_bp.route('/')
@login_required
@role_required('assistant', 'admin')
def dashboard():
    commissions = Commission.query.order_by(Commission.start_date.desc()).all()
    stats = {c.id: {
        'classes': ClassSession.query.filter_by(commission_id=c.id).count(),
        'enrolled': Enrollment.query.filter_by(commission_id=c.id).count(),
        'pending': ClassSession.query.filter_by(commission_id=c.id, video_url=None).count(),
    } for c in commissions}
    return render_template('assistant/dashboard.html', commissions=commissions, stats=stats)


@assistant_bp.route('/commission/<int:cmid>/classes')
@login_required
@role_required('assistant', 'admin')
def commission_classes(cmid):
    commission = Commission.query.get_or_404(cmid)
    sessions = ClassSession.query.filter_by(commission_id=cmid).order_by(ClassSession.date).all()
    return render_template('assistant/classes.html', commission=commission, sessions=sessions)


@assistant_bp.route('/commission/<int:cmid>/classes/new', methods=['GET', 'POST'])
@assistant_bp.route('/classes/<int:csid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('assistant', 'admin')
def class_form(cmid=None, csid=None):
    session_obj = ClassSession.query.get_or_404(csid) if csid else None
    commission = session_obj.commission if session_obj else Commission.query.get_or_404(cmid)

    if request.method == 'POST':
        if session_obj is None:
            last = ClassSession.query.filter_by(
                commission_id=commission.id).order_by(ClassSession.class_number.desc()).first()
            num = (last.class_number + 1) if last else 1
            session_obj = ClassSession(commission_id=commission.id, class_number=num)
            db.session.add(session_obj)

        session_obj.date = _parse_date(request.form.get('date'))
        session_obj.video_url = request.form.get('video_url', '').strip() or None
        session_obj.repo_url = request.form.get('repo_url', '').strip() or None
        session_obj.ai_summary = request.form.get('ai_summary', '').strip() or None
        session_obj.next_steps = request.form.get('next_steps', '').strip() or None
        dur = request.form.get('duration_minutes', '').strip()
        session_obj.duration_seconds = int(dur) * 60 if dur.isdigit() else None
        db.session.commit()
        flash('Clase guardada correctamente.', 'success')
        return redirect(url_for('assistant.commission_classes', cmid=commission.id))

    return render_template('assistant/class_form.html',
                           session=session_obj, commission=commission)
