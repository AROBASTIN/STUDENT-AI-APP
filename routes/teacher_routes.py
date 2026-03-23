import sqlite3
import os
from flask import Blueprint, render_template, session, redirect, url_for, flash, request
from datetime import date

teacher_bp = Blueprint("teacher", __name__, url_prefix='/teacher')

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@teacher_bp.route("/teacher-dashboard")
def teacher_dashboard():
    """Teacher dashboard"""
    if session.get('role') != 'teacher':
        flash("Access denied")
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        
        try:
            pending_doubts = conn.execute(
                "SELECT COUNT(*) as count FROM anonymous_doubts WHERE status = 'Pending'"
            ).fetchone()['count']
        except:
            pending_doubts = 0
        
        total_students = conn.execute(
            "SELECT COUNT(*) as count FROM users WHERE role = 'student'"
        ).fetchone()['count']
        
        conn.close()
        
        return render_template('teacher/teacher_dashboard.html',
                             pending_doubts=pending_doubts,
                             total_students=total_students)
    except Exception as e:
        print(f"Error: {e}")
        return render_template('teacher/teacher_dashboard.html',
                             pending_doubts=0,
                             total_students=0)

@teacher_bp.route("/search", methods=["GET", "POST"])
def search_students():
    """Search students page"""
    if session.get('role') != 'teacher':
        return redirect(url_for('auth.login'))
    
    search_term = ""
    students = []
    
    if request.method == "POST":
        search_term = request.form.get("search", "").strip()
    else:
        search_term = request.args.get("search", "").strip()
    
    if search_term:
        try:
            conn = get_db_connection()
            students = conn.execute("""
                SELECT id, username, department, year, section, 
                       COALESCE(cgpa, 0) as cgpa,
                       COALESCE(risk_level, 'Medium') as risk_level
                FROM users
                WHERE role = 'student' 
                AND (username LIKE ? OR department LIKE ? OR CAST(year AS TEXT) LIKE ?)
                ORDER BY username
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%")).fetchall()
            conn.close()
        except Exception as e:
            print(f"Error searching: {e}")
    
    return render_template('teacher/search_students.html', students=students, search_term=search_term)

@teacher_bp.route("/doubts")
def view_doubts():
    """View all student doubts"""
    if session.get('role') != 'teacher':
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        doubts = conn.execute("""
            SELECT d.id, d.department, d.year, d.subject, d.doubt, 
                   d.reply, d.status, d.created_at,
                   u.username as student_name
            FROM anonymous_doubts d
            LEFT JOIN users u ON d.student_id = u.id
            ORDER BY 
                CASE WHEN d.status = 'Pending' THEN 0 ELSE 1 END,
                d.created_at DESC
        """).fetchall()
        conn.close()
        
        return render_template('teacher/doubts.html', doubts=doubts)
    except Exception as e:
        print(f"Error: {e}")
        return render_template('teacher/doubts.html', doubts=[])

@teacher_bp.route("/reply-doubt/<int:doubt_id>", methods=["GET", "POST"])
def reply_doubt(doubt_id):
    """Reply to a doubt"""
    if session.get('role') != 'teacher':
        return redirect(url_for('auth.login'))
    
    if request.method == "POST":
        reply = request.form.get("reply", "").strip()
        
        if not reply:
            flash("Reply cannot be empty", "error")
            return redirect(url_for('teacher.reply_doubt', doubt_id=doubt_id))
        
        try:
            conn = get_db_connection()
            conn.execute("""
                UPDATE anonymous_doubts
                SET reply = ?, status = 'Replied', replied_at = datetime('now')
                WHERE id = ?
            """, (reply, doubt_id))
            conn.commit()
            conn.close()
            
            flash("Reply submitted successfully!", "success")
            return redirect(url_for('teacher.view_doubts'))
        except Exception as e:
            print(f"Error: {e}")
            flash("Error submitting reply", "error")
    
    try:
        conn = get_db_connection()
        doubt = conn.execute("""
            SELECT id, subject, doubt, department, year
            FROM anonymous_doubts WHERE id = ?
        """, (doubt_id,)).fetchone()
        conn.close()
        
        return render_template('teacher/reply_doubt.html', doubt=doubt, doubt_id=doubt_id)
    except Exception as e:
        print(f"Error: {e}")
        flash("Doubt not found", "error")
        return redirect(url_for('teacher.view_doubts'))

@teacher_bp.route("/class/activity", methods=["GET", "POST"])
def add_class_activity():
    """Add class activity"""
    if session.get('role') != 'teacher':
        return redirect(url_for('auth.login'))
    
    if request.method == "POST":
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        section = request.form.get("section", "").strip()
        subject = request.form.get("subject", "").strip()
        topic = request.form.get("topic", "").strip()
        start_time = request.form.get("start_time", "").strip()
        end_time = request.form.get("end_time", "").strip()
        
        try:
            conn = get_db_connection()
            conn.execute("""
                INSERT INTO class_activity
                (teacher_id, department, year, section, subject, topic,
                 start_time, end_time, activity_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (session.get('user_id'), department, year, section,
                  subject, topic, start_time, end_time, date.today().isoformat()))
            conn.commit()
            conn.close()
            
            flash("Class activity added successfully!")
            return redirect(url_for('teacher.teacher_dashboard'))
        except Exception as e:
            print(f"Error: {e}")
            flash("Error adding activity")
    
    return render_template('teacher/add_class_activity.html')

@teacher_bp.route("/student/<int:student_id>")
def student_detail(student_id):
    """View student details"""
    if session.get('role') != 'teacher':
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        student = conn.execute(
            "SELECT * FROM users WHERE id = ? AND role = 'student'",
            (student_id,)
        ).fetchone()
        
        marks = conn.execute("""
            SELECT subject, marks, semester, created_at
            FROM marks
            WHERE student_id = ?
            ORDER BY semester DESC
        """, (student_id,)).fetchall()
        
        conn.close()
        
        return render_template('teacher/student_detail.html', student=student, marks=marks)
    except Exception as e:
        print(f"Error: {e}")
        flash("Error loading student details")
        return redirect(url_for('teacher.search_students'))