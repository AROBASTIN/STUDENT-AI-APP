from flask import Flask, redirect, url_for, session, flash, render_template
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.student_routes import student_bp
from routes.teacher_routes import teacher_bp
from routes.parent_routes import parent_bp
from routes.academic_routes import academic_bp
from routes.hod_routes import hod_bp
from routes.mentor_routes import mentor_bp
import os

# Initialize Flask app
app = Flask(__name__)

# App Configuration
app.secret_key = 'your-super-secret-key-change-this-in-production-2024'
app.config['SESSION_PERMANENT'] = False

# Register all blueprints with proper URL prefixes
app.register_blueprint(auth_bp)  # Routes: /login, /logout
app.register_blueprint(admin_bp, url_prefix='/admin')  # Routes: /admin/dashboard
app.register_blueprint(student_bp)  # Routes: /dashboard
app.register_blueprint(teacher_bp, url_prefix='/teacher')  # Routes: /teacher/teacher-dashboard
app.register_blueprint(parent_bp, url_prefix='/parent')  # Routes: /parent/parent-dashboard
app.register_blueprint(academic_bp)  # Routes: /add-marks
app.register_blueprint(hod_bp, url_prefix='/hod')  # Routes: /hod/dashboard
app.register_blueprint(mentor_bp, url_prefix='/mentor')  # Routes: /mentor/dashboard

@app.route('/')
def index():
    """Redirect to login or appropriate dashboard based on session"""
    if 'user_id' in session and session.get('logged_in'):
        role = session.get('role')
        
        if role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif role == 'student':
            return redirect(url_for('student.dashboard'))
        elif role == 'teacher':
            return redirect(url_for('teacher.teacher_dashboard'))
        elif role == 'parent':
            return redirect(url_for('parent.parent_dashboard'))
        elif role == 'hod':
            return redirect(url_for('hod.hod_dashboard'))
        elif role == 'mentor':
            return redirect(url_for('mentor.mentor_dashboard'))
        else:
            session.clear()
            return redirect(url_for('auth.login'))
    else:
        return redirect(url_for('auth.login'))

if __name__ == '__main__':
    app.run(debug=True)