from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    avatar_url = db.Column(db.String(255))
    password_hash = db.Column(db.String(256))
    role = db.Column(db.String(20), default='student')  # student, teacher, assistant, admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    enrollments = db.relationship('Enrollment', back_populates='student', lazy='dynamic')

    @property
    def is_admin(self): return self.role == 'admin'
    @property
    def is_teacher(self): return self.role == 'teacher'
    @property
    def is_assistant(self): return self.role == 'assistant'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Teacher(db.Model):
    __tablename__ = 'teachers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    bio = db.Column(db.Text)
    avatar_url = db.Column(db.String(255))
    email = db.Column(db.String(120))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    user = db.relationship('User', foreign_keys=[user_id])
    commissions = db.relationship('Commission', back_populates='teacher', lazy='dynamic')


class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True)
    description = db.Column(db.Text)
    course_type = db.Column(db.String(30), nullable=False)  # Bootcamp, Curso, Carrera, Simulador, e-learning
    thumbnail_url = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    modules = db.relationship('Module', back_populates='course', order_by='Module.order', lazy='dynamic')
    commissions = db.relationship('Commission', back_populates='course', lazy='dynamic')


class Commission(db.Model):
    """A specific run/instance of a course (comisión)"""
    __tablename__ = 'commissions'
    id = db.Column(db.Integer, primary_key=True)
    commission_number = db.Column(db.Integer, unique=True, nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    schedule_time = db.Column(db.String(50))   # "19:00 a 21:30 horas"
    schedule_days = db.Column(db.String(100))  # "Miércoles y Viernes"
    timezone = db.Column(db.String(50), default='America/Argentina/Buenos_Aires')
    discord_url = db.Column(db.String(255))
    repo_url = db.Column(db.String(500))
    next_class_at = db.Column(db.DateTime)

    course = db.relationship('Course', back_populates='commissions')
    teacher = db.relationship('Teacher', back_populates='commissions')
    enrollments = db.relationship('Enrollment', back_populates='commission', lazy='dynamic')
    classes = db.relationship('ClassSession', back_populates='commission', order_by='ClassSession.date', lazy='dynamic')


class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    commission_id = db.Column(db.Integer, db.ForeignKey('commissions.id'), nullable=False)
    status = db.Column(db.String(20), default='inscripto')  # inscripto, pendiente, terminado, aprobado
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    certificate_url = db.Column(db.String(255))

    student = db.relationship('User', back_populates='enrollments')
    commission = db.relationship('Commission', back_populates='enrollments')
    progress = db.relationship('ContentProgress', back_populates='enrollment', lazy='dynamic')


class Module(db.Model):
    __tablename__ = 'modules'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    order = db.Column(db.Integer, nullable=False)

    course = db.relationship('Course', back_populates='modules')
    sections = db.relationship('Section', back_populates='module', order_by='Section.order', lazy='dynamic')


class Section(db.Model):
    """A group of content items within a module"""
    __tablename__ = 'sections'
    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey('modules.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    order = db.Column(db.Integer, nullable=False)

    module = db.relationship('Module', back_populates='sections')
    items = db.relationship('ContentItem', back_populates='section', order_by='ContentItem.order', lazy='dynamic')


class ContentItem(db.Model):
    __tablename__ = 'content_items'
    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    item_type = db.Column(db.String(30))  # pdf, video, link, text
    content_url = db.Column(db.String(500))
    order = db.Column(db.Integer, nullable=False)

    section = db.relationship('Section', back_populates='items')
    progress_records = db.relationship('ContentProgress', back_populates='content_item', lazy='dynamic')


class ContentProgress(db.Model):
    __tablename__ = 'content_progress'
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('enrollments.id'), nullable=False)
    content_item_id = db.Column(db.Integer, db.ForeignKey('content_items.id'), nullable=False)
    read = db.Column(db.Boolean, default=False)
    rating = db.Column(db.Integer)  # 1-5
    read_at = db.Column(db.DateTime)

    enrollment = db.relationship('Enrollment', back_populates='progress')
    content_item = db.relationship('ContentItem', back_populates='progress_records')


class ClassSession(db.Model):
    """A recorded live class"""
    __tablename__ = 'class_sessions'
    id = db.Column(db.Integer, primary_key=True)
    commission_id = db.Column(db.Integer, db.ForeignKey('commissions.id'), nullable=False)
    class_number = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)
    video_url = db.Column(db.String(500))
    repo_url = db.Column(db.String(500))
    ai_summary = db.Column(db.Text)
    next_steps = db.Column(db.Text)
    duration_seconds = db.Column(db.Integer)

    commission = db.relationship('Commission', back_populates='classes')
    attendances = db.relationship('Attendance', back_populates='class_session', lazy='dynamic')


class Attendance(db.Model):
    __tablename__ = 'attendances'
    id = db.Column(db.Integer, primary_key=True)
    class_session_id = db.Column(db.Integer, db.ForeignKey('class_sessions.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(10), default='P')  # P=present, A=absent, L=late

    class_session = db.relationship('ClassSession', back_populates='attendances')
    student = db.relationship('User')
