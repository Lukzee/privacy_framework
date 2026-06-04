import os
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, StudentRecord
from utils.data_gen import generate_synthetic_data
from utils.privacy_logic import apply_hashing, apply_k_anonymity, apply_differential_privacy, hybrid_convergence
import pandas as pd
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'msc_project_secret_key_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///privacy_framework.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

from functools import wraps

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                flash("Access Denied: Unauthorized role for this module.")
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'student':
        record = StudentRecord.query.filter_by(student_id=current_user.student_id).first()
        return render_template('student_dashboard.html', record=record)
    elif current_user.role == 'lecturer':
        return render_template('lecturer_dashboard.html')
    elif current_user.role == 'security_officer':
        return render_template('security_dashboard.html')
    return render_template('dashboard.html', role=current_user.role)

@app.route('/data-collection')
@login_required
@role_required(['admin', 'security_officer'])
def data_collection():
    records = StudentRecord.query.all()
    return render_template('data_collection.html', records=records)

@app.route('/generate-data', methods=['POST'])
@login_required
@role_required(['admin'])
def generate_data():
    num_records = int(request.form.get('num_records', 100))
    df_on, df_off = generate_synthetic_data(num_records)
    
    # Merge and store in DB (simulated)
    df_merged = hybrid_convergence(df_on, df_off)
    
    # Clear old records for demo
    StudentRecord.query.delete()
    
    for _, row in df_merged.iterrows():
        record = StudentRecord(
            student_id=row['student_id'],
            name=row['name'],
            age=row['age'],
            gender=row['gender'],
            department=row['department'],
            lms_login=row['lms_login'],
            assignment_status=row['assignment_status'],
            ip_address=row['ip_address'],
            device=row['device'],
            biometric_attendance=row['biometric_attendance'],
            library_usage=row['library_usage'],
            campus_movement=row['campus_movement'],
            rfid_access=row['rfid_access']
        )
        db.session.add(record)
    db.session.commit()
    
    flash(f'Successfully generated {num_records} records.')
    return redirect(url_for('data_collection'))

@app.route('/privacy-processing')
@login_required
@role_required(['admin', 'security_officer'])
def privacy_processing():
    records = StudentRecord.query.all()
    return render_template('privacy_processing.html', records=records)

@app.route('/apply-privacy', methods=['POST'])
@login_required
@role_required(['admin', 'security_officer'])
def apply_privacy():
    action = request.form.get('action')
    records = StudentRecord.query.all()
    if not records:
        flash("No data to process. Please generate data first.")
        return redirect(url_for('data_collection'))
        
    df = pd.DataFrame([{k: v for k, v in r.__dict__.items() if k != '_sa_instance_state'} for r in records])
    
    original_data = df.to_dict(orient='records')
    
    if action == 'hashing':
        df = apply_hashing(df)
    elif action == 'k-anonymity':
        df = apply_k_anonymity(df)
    elif action == 'differential-privacy':
        df = apply_differential_privacy(df)
    
    processed_data = df.to_dict(orient='records')
    return render_template('privacy_processing.html', records=records, processed_data=processed_data, original_data=original_data, action=action)

@app.route('/analytics')
@login_required
@role_required(['admin', 'lecturer', 'security_officer'])
def analytics():
    records = StudentRecord.query.all()
    if not records:
        return render_template('analytics.html', dept_counts={}, gender_counts={}, total=0)
        
    df = pd.DataFrame([{k: v for k, v in r.__dict__.items() if k != '_sa_instance_state'} for r in records])
    dept_counts = df['department'].value_counts().to_dict()
    gender_counts = df['gender'].value_counts().to_dict()
    total = len(df)
        
    return render_template('analytics.html', dept_counts=dept_counts, gender_counts=gender_counts, total=total)

@app.route('/attack-simulation')
@login_required
def attack_simulation():
    return render_template('attack_simulation.html')

def init_db():
    with app.app_context():
        db.create_all()
        # Create demo users
        if not User.query.filter_by(username='admin').first():
            # Admin
            admin = User(username='admin', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Student (Linked to STU00001)
            student = User(username='student', role='student', student_id='STU00001')
            student.set_password('student123')
            db.session.add(student)

            # Lecturer
            lecturer = User(username='lecturer', role='lecturer')
            lecturer.set_password('lecturer123')
            db.session.add(lecturer)

            # Security Officer
            officer = User(username='officer', role='security_officer')
            officer.set_password('officer123')
            db.session.add(officer)
            
            db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
