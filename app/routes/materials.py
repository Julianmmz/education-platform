from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from ..models import db, Enrollment, Commission, Module, ContentProgress, ContentItem

materials_bp = Blueprint('materials', __name__)


@materials_bp.route('/course/<int:enrollment_id>/materials')
@login_required
def materials(enrollment_id):
    enrollment = Enrollment.query.filter_by(
        id=enrollment_id, student_id=current_user.id
    ).first_or_404()

    course = enrollment.commission.course
    modules = Module.query.filter_by(course_id=course.id).order_by(Module.order).all()

    active_module_order = request.args.get('module', 1, type=int)
    active_module = next(
        (m for m in modules if m.order == active_module_order),
        modules[0] if modules else None
    )

    read_ids = set()
    if active_module:
        item_ids = [
            item.id
            for section in active_module.sections
            for item in section.items
        ]
        read_ids = {
            p.content_item_id
            for p in ContentProgress.query.filter(
                ContentProgress.enrollment_id == enrollment_id,
                ContentProgress.content_item_id.in_(item_ids),
                ContentProgress.read == True,
            ).all()
        }

    return render_template(
        'courses/materials.html',
        enrollment=enrollment,
        course=course,
        modules=modules,
        active_module=active_module,
        read_ids=read_ids,
    )


@materials_bp.route('/api/content/<int:item_id>/read', methods=['POST'])
@login_required
def mark_read(item_id):
    enrollment_id = request.json.get('enrollment_id')
    enrollment = Enrollment.query.filter_by(
        id=enrollment_id, student_id=current_user.id
    ).first_or_404()

    progress = ContentProgress.query.filter_by(
        enrollment_id=enrollment_id,
        content_item_id=item_id,
    ).first()

    if not progress:
        progress = ContentProgress(
            enrollment_id=enrollment_id,
            content_item_id=item_id,
        )
        db.session.add(progress)

    progress.read = True
    from datetime import datetime
    progress.read_at = datetime.utcnow()
    db.session.commit()

    return jsonify({'ok': True})


@materials_bp.route('/api/content/<int:item_id>/rate', methods=['POST'])
@login_required
def rate_content(item_id):
    enrollment_id = request.json.get('enrollment_id')
    rating = request.json.get('rating')

    enrollment = Enrollment.query.filter_by(
        id=enrollment_id, student_id=current_user.id
    ).first_or_404()

    progress = ContentProgress.query.filter_by(
        enrollment_id=enrollment_id,
        content_item_id=item_id,
    ).first()

    if not progress:
        progress = ContentProgress(
            enrollment_id=enrollment_id,
            content_item_id=item_id,
        )
        db.session.add(progress)

    progress.rating = rating
    db.session.commit()
    return jsonify({'ok': True})
