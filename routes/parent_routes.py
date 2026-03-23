import sqlite3
import os
from flask import Blueprint, render_template, session, redirect, url_for, flash

parent_bp = Blueprint("parent", __name__, url_prefix='/parent')

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@parent_bp.route("/parent-dashboard")
def parent_dashboard():
    """Parent dashboard - shows all linked children"""
    if session.get('role') != 'parent':
        flash("Access denied")
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        parent_id = session.get('user_id')
        
        children = conn.execute("""
            SELECT u.id, u.username, u.department, u.year, u.section, u.cgpa, u.risk_level
            FROM users u
            INNER JOIN parent_student ps ON u.id = ps.student_id
            WHERE ps.parent_id = ?
        """, (parent_id,)).fetchall()
        
        conn.close()
        
        return render_template('parent/dashboard.html', children=children)
    except Exception as e:
        print(f"Error loading parent dashboard: {e}")
        return render_template('parent/dashboard.html', children=[])

@parent_bp.route("/view-student/<int:student_id>")
def view_student(student_id):
    """View detailed performance of a specific student"""
    if session.get('role') != 'parent':
        flash("Access denied")
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        parent_id = session.get('user_id')
        
        # Verify parent has access
        access = conn.execute("""
            SELECT * FROM parent_student 
            WHERE parent_id = ? AND student_id = ?
        """, (parent_id, student_id)).fetchone()
        
        if not access:
            flash("You don't have access to this student's data")
            return redirect(url_for('parent.parent_dashboard'))
        
        # Get student details
        student = conn.execute(
            "SELECT * FROM users WHERE id = ?", 
            (student_id,)
        ).fetchone()
        
        # Get student marks
        marks = conn.execute("""
            SELECT subject, marks, semester, created_at
            FROM marks 
            WHERE student_id = ? 
            ORDER BY semester DESC, created_at DESC
        """, (student_id,)).fetchall()
        
        conn.close()
        
        return render_template('parent/student_detail.html', 
                             student=student, 
                             marks=marks)
    except Exception as e:
        print(f"Error loading student details: {e}")
        flash("Error loading student details")
        return redirect(url_for('parent.parent_dashboard'))