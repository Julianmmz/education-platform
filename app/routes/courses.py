from flask import Blueprint, render_template, request, abort
from flask_login import login_required, current_user
from ..models import db, Enrollment, Commission, Course

courses_bp = Blueprint('courses', __name__)


@courses_bp.route('/')
@courses_bp.route('/dashboard')
@login_required
def dashboard():
    course_type = request.args.get('type', '')
    status = request.args.get('status', '')
    query_str = request.args.get('q', '')

    enrollments_q = (
        Enrollment.query
        .join(Commission)
        .join(Course)
        .filter(Enrollment.student_id == current_user.id)
    )

    if course_type:
        enrollments_q = enrollments_q.filter(Course.course_type == course_type)
    if status:
        enrollments_q = enrollments_q.filter(Enrollment.status == status)
    if query_str:
        enrollments_q = enrollments_q.filter(Course.title.ilike(f'%{query_str}%'))

    enrollments = enrollments_q.all()
    return render_template(
        'courses/dashboard.html',
        enrollments=enrollments,
        active_type=course_type,
        active_status=status,
        query=query_str,
    )


@courses_bp.route('/course/<int:enrollment_id>')
@login_required
def course_detail(enrollment_id):
    enrollment = Enrollment.query.filter_by(
        id=enrollment_id, student_id=current_user.id
    ).first_or_404()
    commission = enrollment.commission
    course = commission.course
    return render_template(
        'courses/detail.html',
        enrollment=enrollment,
        commission=commission,
        course=course,
    )
