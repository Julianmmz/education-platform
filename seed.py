"""Run once to populate the database with demo data."""
from datetime import date, datetime
from app import create_app
from app.models import db, User, Teacher, Course, Commission, Enrollment, Module, Section, ContentItem, ClassSession, Attendance

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    # Users
    admin = User(name='Admin EduPlatform', email='admin@eduplatform.com', role='admin')
    admin.set_password('admin1234')
    db.session.add(admin)

    assistant_user = User(name='Sofia Asistente', email='asistente@eduplatform.com', role='assistant')
    assistant_user.set_password('assist1234')
    db.session.add(assistant_user)

    teacher_user = User(name='Esteban Calabria', email='esteban@eduplatform.com', role='teacher')
    teacher_user.set_password('teacher1234')
    db.session.add(teacher_user)

    student = User(name='Estudiante Demo', email='estudiante@eduplatform.com', role='student')
    student.set_password('demo1234')
    db.session.add(student)

    student2 = User(name='Maria Garcia', email='mgarcia@gmail.com', role='student')
    student2.set_password('demo1234')
    db.session.add(student2)

    student3 = User(name='Lucas Perez', email='lperez@gmail.com', role='student')
    student3.set_password('demo1234')
    db.session.add(student3)

    db.session.flush()

    # Teacher entity linked to teacher_user
    teacher = Teacher(
        name='Esteban Calabria',
        bio='Full Stack Developer & AI Instructor',
        email='esteban@eduplatform.com',
        user_id=teacher_user.id,
    )
    db.session.add(teacher)

    # Course
    course = Course(
        title='Full Stack AI Solutions',
        slug='full-stack-ai-solutions',
        description='Bootcamp intensivo de desarrollo Full Stack con herramientas de IA.',
        course_type='Bootcamp',
    )
    db.session.add(course)

    db.session.flush()

    # Commission
    commission = Commission(
        commission_number=86168,
        course_id=course.id,
        teacher_id=teacher.id,
        start_date=date(2026, 3, 4),
        end_date=date(2026, 7, 24),
        schedule_time='19:00 a 21:30 horas',
        schedule_days='Miércoles y Viernes',
        next_class_at=datetime(2026, 6, 24, 19, 0),
        discord_url='https://discord.gg/example',
        repo_url='https://github.com/estebancalabria/fullstack-ai-dev',
    )
    db.session.add(commission)
    db.session.flush()

    # Enrollments for all students
    enrollment = Enrollment(student_id=student.id, commission_id=commission.id, status='inscripto')
    enrollment2 = Enrollment(student_id=student2.id, commission_id=commission.id, status='inscripto')
    enrollment3 = Enrollment(student_id=student3.id, commission_id=commission.id, status='pendiente')
    db.session.add_all([enrollment, enrollment2, enrollment3])

    # Modules and content
    # Public PDF URLs for demo (Mozilla PDF.js test files)
    pdf_urls = [
        'https://mozilla.github.io/pdf.js/web/viewer.html?file=https://mozilla.github.io/pdf.js/examples/learning/helloworld.pdf',
        'https://mozilla.github.io/pdf.js/web/viewer.html?file=https://raw.githubusercontent.com/mozilla/pdf.js/ba2edeae/examples/learning/helloworld.pdf',
        'https://pdfobject.com/pdf/sample.pdf',
    ]

    mod_titles = [
        'Python Fundamentos',
        'Desarrollo Web',
        'APIs REST',
        'Frontend con Web Components',
        'Inteligencia Artificial',
    ]

    item_names_intro = ['Presentación del módulo', 'Organización del curso', 'Objetivos del módulo', 'Glosario de términos']
    item_names_practica = ['Ejercicio guiado', 'Proyecto práctico', 'Desafío integrador']

    for mod_num in range(1, 6):
        module = Module(
            course_id=course.id,
            title=f'Módulo {mod_num} — {mod_titles[mod_num - 1]}',
            order=mod_num,
        )
        db.session.add(module)
        db.session.flush()

        for sec_num in range(1, 3):
            section = Section(
                module_id=module.id,
                title=f'{"Bienvenida e Introducción" if sec_num == 1 else "Práctica y Ejercicios"} — {mod_titles[mod_num - 1]}',
                order=sec_num,
            )
            db.session.add(section)
            db.session.flush()

            names = item_names_intro if sec_num == 1 else item_names_practica
            for item_num, item_name in enumerate(names, 1):
                item = ContentItem(
                    section_id=section.id,
                    title=item_name,
                    item_type='pdf',
                    content_url='https://pdfobject.com/pdf/sample.pdf',
                    order=item_num,
                )
                db.session.add(item)

    # Class sessions
    class_dates = [
        date(2026, 4, 10), date(2026, 4, 15), date(2026, 4, 17),
        date(2026, 4, 22), date(2026, 4, 24), date(2026, 4, 29),
        date(2026, 5, 6), date(2026, 5, 8), date(2026, 5, 13),
        date(2026, 5, 15), date(2026, 5, 20), date(2026, 5, 22),
        date(2026, 6, 3), date(2026, 6, 5), date(2026, 6, 10),
        date(2026, 6, 12), date(2026, 6, 17),
    ]

    for i, d in enumerate(class_dates, 1):
        session = ClassSession(
            commission_id=commission.id,
            class_number=i,
            date=d,
            ai_summary=f'En esta clase (#{i}) el docente presentó conceptos fundamentales del módulo {(i-1)//3 + 1}. Se trabajó sobre ejercicios prácticos, resolución de dudas y se introdujeron las herramientas del día. Los estudiantes practicaron en tiempo real con el docente.' if i < 15 else None,
            next_steps=f'Esteban\n• Revisar el material complementario del módulo\n• Completar los ejercicios de práctica del repositorio\n• Preparar dudas para la próxima clase' if i < 15 else None,
            duration_seconds=8160,
        )
        db.session.add(session)
        db.session.flush()

        import random
        for s_user, absent_at in [(student, 5), (student2, 3), (student3, 8)]:
            status = 'A' if i == absent_at else 'P'
            db.session.add(Attendance(class_session_id=session.id, student_id=s_user.id, status=status))

    db.session.commit()
    print('Seed completado. Usuario: estudiante@eduplatform.com / demo1234')
