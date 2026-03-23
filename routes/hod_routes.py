import sqlite3
import os
from flask import Blueprint, render_template, session, redirect, url_for, flash

hod_bp = Blueprint("hod", __name__, url_prefix='/hod')

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@hod_bp.route("/dashboard")
def hod_dashboard():
    """HOD Dashboard"""
    if session.get('role') != 'hod':
        flash("Access denied")
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        dept = session.get('department', 'Computer Science')
        
        total_students = conn.execute(
            "SELECT COUNT(*) as count FROM users WHERE role = 'student' AND department = ?",
            (dept,)
        ).fetchone()['count']
        
        conn.close()
        
        return render_template('hod/dashboard.html',
                             total_students=total_students,
                             department=dept)
    except Exception as e:
        print(f"Error: {e}")
        return render_template('hod/dashboard.html')
@hod_bp.route("/students")
def view_students():
    """View all students in department with academic data"""
    if session.get('role') != 'hod':
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        dept = session.get('department', 'Computer Science')
        
        students = conn.execute("""
            SELECT u.id, u.username, u.year, u.section, 
                   COALESCE(u.cgpa, 0) as cgpa,
                   COALESCE(u.risk_level, 'Medium') as risk_level,
                   COUNT(m.id) as subjects_count,
                   AVG(m.marks) as avg_marks
            FROM users u
            LEFT JOIN marks m ON u.id = m.student_id
            WHERE u.role = 'student' AND u.department = ?
            GROUP BY u.id
            ORDER BY u.year, u.section, u.username
        """, (dept,)).fetchall()
        
        conn.close()
        
        return render_template('hod/students.html', students=students, department=dept)
    except Exception as e:
        print(f"Error loading students: {e}")
        flash("Error loading students", "error")
        return render_template('hod/students.html', students=[])