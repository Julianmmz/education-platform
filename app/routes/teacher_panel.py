from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from sqlalchemy import func
from ..utils import role_required
from ..models import (db, Teacher, Commission, Enrollment, User,
                      ClassSession, Attendance, Module, Section,
                      ContentItem, ContentProgress)

teacher_bp = Blueprint('teacher', __name__, url_prefix='/teacher')


def _get_teacher():
    """Return Teacher entity linked to the current user, or None."""
    return Teacher.query.filter_by(user_id=current_user.id).first()


@teacher_bp.route('/')
@login_required
@role_required('teacher', 'admin')
def dashboard():
    teacher = _get_teacher()
    if not teacher and current_user.role != 'admin':
        abort(403)

    # Admin sees all; teacher sees their own
    if current_user.role == 'admin':
        commissions = Commission.query.order_by(Commission.start_date.desc()).all()
    else:
        commissions = Commission.query.filter_by(teacher_id=teacher.id).all()

    # Per-commission quick stats
    stats = {}
    for c in commissions:
        enrolled = Enrollment.query.filter_by(commission_id=c.id).count()
        total_classes = ClassSession.query.filter_by(commission_id=c.id).count()
        stats[c.id] = {'enrolled': enrolled, 'total_classes': total_classes}

    return render_template('teacher/dashboard.html',
                           commissions=commissions, stats=stats, teacher=teacher)


@teacher_bp.route('/commission/<int:cmid>')
@login_required
@role_required('teacher', 'admin')
def commission_overview(cmid):
    commission = Commission.query.get_or_404(cmid)
    enrollments = (Enrollment.query
                   .filter_by(commission_id=cmid)
                   .join(User)
                   .order_by(User.name)
                   .all())
    total_classes = ClassSession.query.filter_by(commission_id=cmid).count()
    return render_template('teacher/commission.html',
                           commission=commission,
                           enrollments=enrollments,
                           total_classes=total_classes)


@teacher_bp.route('/commission/<int:cmid>/progress')
@login_required
@role_required('teacher', 'admin')
def progress(cmid):
    commission = Commission.query.get_or_404(cmid)
    course = commission.course

    # All enrolled students
    enrollments = (Enrollment.query
                   .filter_by(commission_id=cmid)
                   .join(User).order_by(User.name).all())

    # All content items (flat list across all modules)
    modules = Module.query.filter_by(course_id=course.id).order_by(Module.order).all()
    all_items = []
    for mod in modules:
        for sec in mod.sections.order_by(Section.order):
            for item in sec.items.order_by(ContentItem.order):
                all_items.append({'item': item, 'module': mod.order, 'section': sec.title})

    # Build progress matrix: {enrollment_id: {item_id: ContentProgress}}
    enrollment_ids = [e.id for e in enrollments]
    item_ids = [r['item'].id for r in all_items]

    progress_records = {}
    if enrollment_ids and item_ids:
        records = ContentProgress.query.filter(
            ContentProgress.enrollment_id.in_(enrollment_ids),
            ContentProgress.content_item_id.in_(item_ids),
        ).all()
        for rec in records:
            progress_records.setdefault(rec.enrollment_id, {})[rec.content_item_id] = rec

    # Per-student totals
    student_totals = {
        eid: sum(1 for iid in item_ids if progress_records.get(eid, {}).get(iid, {}) and
                 progress_records[eid][iid].read)
        for eid in enrollment_ids
    }

    return render_template('teacher/progress.html',
                           commission=commission,
                           enrollments=enrollments,
                           all_items=all_items,
                           progress_records=progress_records,
                           student_totals=student_totals,
                           total_items=len(all_items))


@teacher_bp.route('/commission/<int:cmid>/attendance')
@login_required
@role_required('teacher', 'admin')
def attendance(cmid):
    commission = Commission.query.get_or_404(cmid)

    enrollments = (Enrollment.query
                   .filter_by(commission_id=cmid)
                   .join(User).order_by(User.name).all())

    sessions = (ClassSession.query
                .filter_by(commission_id=cmid)
                .order_by(ClassSession.date).all())

    # Build grid: {student_id: {session_id: status}}
    student_ids = [e.student_id for e in enrollments]
    session_ids = [s.id for s in sessions]

    att_records = {}
    if student_ids and session_ids:
        records = Attendance.query.filter(
            Attendance.student_id.in_(student_ids),
            Attendance.class_session_id.in_(session_ids),
        ).all()
        for rec in records:
            att_records.setdefault(rec.student_id, {})[rec.class_session_id] = rec.status

    # Per-student attendance count
    student_att = {}
    for e in enrollments:
        sid_map = att_records.get(e.student_id, {})
        present = sum(1 for v in sid_map.values() if v == 'P')
        absent  = sum(1 for v in sid_map.values() if v == 'A')
        student_att[e.student_id] = {'present': present, 'absent': absent,
                                     'pct': round(present / len(sessions) * 100) if sessions else 0}

    return render_template('teacher/attendance.html',
                           commission=commission,
                           enrollments=enrollments,
                           sessions=sessions,
                           att_records=att_records,
                           student_att=student_att)
