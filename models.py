from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False) # admin, student, lecturer, security_officer
    student_id = db.Column(db.String(50), nullable=True) # Linked student record for Student role

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class StudentRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50))
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    department = db.Column(db.String(100))
    lms_login = db.Column(db.String(50))
    assignment_status = db.Column(db.String(50))
    ip_address = db.Column(db.String(50))
    device = db.Column(db.String(50))
    biometric_attendance = db.Column(db.String(50))
    library_usage = db.Column(db.Integer)
    campus_movement = db.Column(db.String(100))
    rfid_access = db.Column(db.String(50))
    is_protected = db.Column(db.Boolean, default=False)
