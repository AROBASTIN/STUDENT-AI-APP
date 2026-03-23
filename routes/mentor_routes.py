import sqlite3
import os
from flask import Blueprint, render_template, session, redirect, url_for, flash

mentor_bp = Blueprint("mentor", __name__, url_prefix='/mentor')

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@mentor_bp.route("/dashboard")
def mentor_dashboard():
    """Mentor Dashboard - Show assigned students"""
    if session.get('role') != 'mentor':
        flash("Access denied")
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        mentor_id = session.get('user_id')
        
        mentees = conn.execute("""
            SELECT u.id, u.username, u.department, u.year, u.section, 
                   COALESCE(u.cgpa, 0) as cgpa,
                   COALESCE(u.risk_level, 'Medium') as risk_level,
                   COUNT(m.id) as subjects_count
            FROM users u
            LEFT JOIN marks m ON u.id = m.student_id
            INNER JOIN mentor_students ms ON u.id = ms.student_id
            WHERE ms.mentor_id = ? AND u.role = 'student'
            GROUP BY u.id
            ORDER BY u.username
        """, (mentor_id,)).fetchall()
        
        high_risk = sum(1 for m in mentees if m['risk_level'] == 'High')
        cgpa_values = [m['cgpa'] for m in mentees if m['cgpa'] > 0]
        avg_cgpa = sum(cgpa_values) / len(cgpa_values) if cgpa_values else 0
        
        conn.close()
        
        return render_template('mentor/dashboard.html',
                             mentees=mentees,
                             total_mentees=len(mentees),
                             high_risk=high_risk,
                             avg_cgpa=round(avg_cgpa, 2))
    except Exception as e:
        print(f"Error loading mentor dashboard: {e}")
        flash("Error loading dashboard", "error")
        return render_template('mentor/dashboard.html', mentees=[])