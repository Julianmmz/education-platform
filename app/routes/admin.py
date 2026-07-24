from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from ..utils import role_required
from ..models import db, User, Teacher, Course, Commission, Enrollment, Module, Section, ContentItem, ClassSession

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def _parse_date(s):
    try:
        return datetime.strptime(s, '%Y-%m-%d').date() if s else None
    except ValueError:
        return None


def _parse_dt(s):
    try:
        return datetime.strptime(s, '%Y-%m-%dT%H:%M') if s else None
    except ValueError:
        return None


# ─── DASHBOARD ────────────────────────────────────────────────────────────────

@admin_bp.route('/')
@login_required
@role_required('admin')
def dashboard():
    stats = {
        'students':  User.query.filter_by(role='student').count(),
        'teachers':  Teacher.query.count(),
        'courses':   Course.query.count(),
        'commissions': Commission.query.count(),
        'classes':   ClassSession.query.count(),
        'content':   ContentItem.query.count(),
        'enrollments': Enrollment.query.count(),
    }
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_classes = ClassSession.query.order_by(ClassSession.date.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats,
                           recent_users=recent_users, recent_classes=recent_classes)


# ─── USERS ────────────────────────────────────────────────────────────────────

@admin_bp.route('/users')
@login_required
@role_required('admin')
def users():
    role_filter = request.args.get('role', '')
    q = User.query
    if role_filter:
        q = q.filter_by(role=role_filter)
    all_users = q.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users, role_filter=role_filter)


@admin_bp.route('/users/<int:user_id>/role', methods=['POST'])
@login_required
@role_required('admin')
def change_role(user_id):
    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role')
    if new_role in ('student', 'teacher', 'assistant', 'admin'):
        user.role = new_role
        db.session.commit()
        flash(f'Rol de {user.name} actualizado a {new_role}.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/new', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def new_user():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        if User.query.filter_by(email=email).first():
            flash('Ya existe un usuario con ese email.', 'error')
            return redirect(url_for('admin.new_user'))
        user = User(
            name=request.form.get('name', '').strip(),
            email=email,
            role=request.form.get('role', 'student'),
        )
        user.set_password(request.form.get('password', 'changeme123'))
        db.session.add(user)
        db.session.commit()
        flash(f'Usuario {user.name} creado.', 'success')
        return redirect(url_for('admin.users'))
    return render_template('admin/user_form.html', user=None)


# ─── TEACHERS ─────────────────────────────────────────────────────────────────

@admin_bp.route('/teachers')
@login_required
@role_required('admin')
def teachers():
    all_teachers = Teacher.query.all()
    return render_template('admin/teachers.html', teachers=all_teachers)


@admin_bp.route('/teachers/new', methods=['GET', 'POST'])
@admin_bp.route('/teachers/<int:tid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def teacher_form(tid=None):
    teacher = Teacher.query.get_or_404(tid) if tid else None
    teacher_users = User.query.filter_by(role='teacher').all()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('El nombre es obligatorio.', 'error')
            return redirect(request.url)
        if teacher is None:
            teacher = Teacher()
            db.session.add(teacher)
        teacher.name = name
        teacher.bio = request.form.get('bio', '').strip()
        teacher.email = request.form.get('email', '').strip()
        uid = request.form.get('user_id')
        teacher.user_id = int(uid) if uid else None
        db.session.commit()
        flash('Docente guardado.', 'success')
        return redirect(url_for('admin.teachers'))
    return render_template('admin/teacher_form.html', teacher=teacher, teacher_users=teacher_users)


# ─── COURSES ──────────────────────────────────────────────────────────────────

@admin_bp.route('/courses')
@login_required
@role_required('admin')
def courses():
    all_courses = Course.query.order_by(Course.title).all()
    return render_template('admin/courses.html', courses=all_courses)


@admin_bp.route('/courses/new', methods=['GET', 'POST'])
@admin_bp.route('/courses/<int:cid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def course_form(cid=None):
    course = Course.query.get_or_404(cid) if cid else None
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        if not title:
            flash('El título es obligatorio.', 'error')
            return redirect(request.url)
        if course is None:
            course = Course()
            db.session.add(course)
        course.title = title
        course.course_type = request.form.get('course_type', 'Curso')
        course.description = request.form.get('description', '').strip()
        import re
        course.slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
        db.session.commit()
        flash('Curso guardado.', 'success')
        return redirect(url_for('admin.courses'))
    return render_template('admin/course_form.html', course=course)


# ─── COMMISSIONS ──────────────────────────────────────────────────────────────

@admin_bp.route('/courses/<int:cid>/commissions')
@login_required
@role_required('admin')
def commissions(cid):
    course = Course.query.get_or_404(cid)
    all_c = Commission.query.filter_by(course_id=cid).all()
    return render_template('admin/commissions.html', course=course, commissions=all_c)


@admin_bp.route('/courses/<int:cid>/commissions/new', methods=['GET', 'POST'])
@admin_bp.route('/commissions/<int:cmid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def commission_form(cid=None, cmid=None):
    commission = Commission.query.get_or_404(cmid) if cmid else None
    course = commission.course if commission else Course.query.get_or_404(cid)
    teachers = Teacher.query.order_by(Teacher.name).all()

    if request.method == 'POST':
        if commission is None:
            commission = Commission(course_id=course.id)
            db.session.add(commission)
        commission.commission_number = int(request.form.get('commission_number', 0))
        tid = request.form.get('teacher_id')
        commission.teacher_id = int(tid) if tid else None
        commission.start_date = _parse_date(request.form.get('start_date'))
        commission.end_date = _parse_date(request.form.get('end_date'))
        commission.schedule_time = request.form.get('schedule_time', '').strip()
        commission.schedule_days = request.form.get('schedule_days', '').strip()
        commission.discord_url = request.form.get('discord_url', '').strip() or None
        commission.repo_url = request.form.get('repo_url', '').strip() or None
        commission.next_class_at = _parse_dt(request.form.get('next_class_at'))
        db.session.commit()
        flash('Comisión guardada.', 'success')
        return redirect(url_for('admin.commissions', cid=course.id))
    return render_template('admin/commission_form.html',
                           commission=commission, course=course, teachers=teachers)


# ─── MODULES & CONTENT ────────────────────────────────────────────────────────

@admin_bp.route('/commissions/<int:cmid>/modules')
@login_required
@role_required('admin')
def modules(cmid):
    commission = Commission.query.get_or_404(cmid)
    mods = Module.query.filter_by(course_id=commission.course_id).order_by(Module.order).all()
    return render_template('admin/modules.html', commission=commission, modules=mods)


@admin_bp.route('/commissions/<int:cmid>/modules/new', methods=['POST'])
@login_required
@role_required('admin')
def new_module(cmid):
    commission = Commission.query.get_or_404(cmid)
    title = request.form.get('title', '').strip()
    if title:
        last = Module.query.filter_by(course_id=commission.course_id).order_by(Module.order.desc()).first()
        order = (last.order + 1) if last else 1
        db.session.add(Module(course_id=commission.course_id, title=title, order=order))
        db.session.commit()
        flash('Módulo creado.', 'success')
    return redirect(url_for('admin.modules', cmid=cmid))


@admin_bp.route('/modules/<int:mid>/sections/new', methods=['POST'])
@login_required
@role_required('admin')
def new_section(mid):
    module = Module.query.get_or_404(mid)
    title = request.form.get('title', '').strip()
    cmid = request.form.get('cmid', type=int)
    if title:
        last = Section.query.filter_by(module_id=mid).order_by(Section.order.desc()).first()
        order = (last.order + 1) if last else 1
        db.session.add(Section(module_id=mid, title=title, order=order))
        db.session.commit()
        flash('Sección creada.', 'success')
    return redirect(url_for('admin.modules', cmid=cmid))


@admin_bp.route('/sections/<int:sid>/items/new', methods=['POST'])
@login_required
@role_required('admin')
def new_content_item(sid):
    section = Section.query.get_or_404(sid)
    title = request.form.get('title', '').strip()
    cmid = request.form.get('cmid', type=int)
    if title:
        last = ContentItem.query.filter_by(section_id=sid).order_by(ContentItem.order.desc()).first()
        order = (last.order + 1) if last else 1
        db.session.add(ContentItem(
            section_id=sid, title=title,
            item_type=request.form.get('item_type', 'pdf'),
            content_url=request.form.get('content_url', '').strip() or None,
            order=order,
        ))
        db.session.commit()
        flash('Contenido agregado.', 'success')
    return redirect(url_for('admin.modules', cmid=cmid))


@admin_bp.route('/items/<int:iid>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_item(iid):
    item = ContentItem.query.get_or_404(iid)
    cmid = request.form.get('cmid', type=int)
    db.session.delete(item)
    db.session.commit()
    flash('Contenido eliminado.', 'success')
    return redirect(url_for('admin.modules', cmid=cmid))


# ─── CLASSES ──────────────────────────────────────────────────────────────────

@admin_bp.route('/commissions/<int:cmid>/classes')
@login_required
@role_required('admin', 'assistant')
def classes(cmid):
    commission = Commission.query.get_or_404(cmid)
    sessions = ClassSession.query.filter_by(commission_id=cmid).order_by(ClassSession.date).all()
    return render_template('admin/classes.html', commission=commission, sessions=sessions)


@admin_bp.route('/commissions/<int:cmid>/classes/new', methods=['GET', 'POST'])
@admin_bp.route('/classes/<int:csid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'assistant')
def class_form(cmid=None, csid=None):
    session_obj = ClassSession.query.get_or_404(csid) if csid else None
    commission = session_obj.commission if session_obj else Commission.query.get_or_404(cmid)

    if request.method == 'POST':
        if session_obj is None:
            last = ClassSession.query.filter_by(commission_id=commission.id).order_by(ClassSession.class_number.desc()).first()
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
        flash('Clase guardada.', 'success')
        return redirect(url_for('admin.classes', cmid=commission.id))
    return render_template('admin/class_form.html', session=session_obj, commission=commission)


@admin_bp.route('/classes/<int:csid>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_class(csid):
    s = ClassSession.query.get_or_404(csid)
    cmid = s.commission_id
    db.session.delete(s)
    db.session.commit()
    flash('Clase eliminada.', 'success')
    return redirect(url_for('admin.classes', cmid=cmid))
