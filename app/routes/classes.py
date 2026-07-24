from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from ..models import Enrollment, ClassSession, Attendance

classes_bp = Blueprint('classes', __name__)


@classes_bp.route('/course/<int:enrollment_id>/classes')
@login_required
def recorded_classes(enrollment_id):
    enrollment = Enrollment.query.filter_by(
        id=enrollment_id, student_id=current_user.id
    ).first_or_404()

    commission = enrollment.commission
    sessions = ClassSession.query.filter_by(
        commission_id=commission.id
    ).order_by(ClassSession.date).all()

    active_class_id = request.args.get('class_id', type=int)
    if not active_class_id and sessions:
        active_class_id = sessions[-1].id

    active_session = next((s for s in sessions if s.id == active_class_id), None)

    attendances = {
        a.class_session_id: a.status
        for a in Attendance.query.filter(
            Attendance.student_id == current_user.id,
            Attendance.class_session_id.in_([s.id for s in sessions]),
        ).all()
    }

    return render_template(
        'courses/classes.html',
        enrollment=enrollment,
        commission=commission,
        sessions=sessions,
        active_session=active_session,
        attendances=attendances,
    )
