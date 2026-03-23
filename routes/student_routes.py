import sqlite3
import os
from flask import Blueprint, render_template, session, redirect, url_for, flash, request

student_bp = Blueprint("student", __name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def calculate_cgpa(marks):
    if not marks:
        return 0.0
    
    total_points = 0
    total_subjects = 0
    
    for mark in marks:
        if mark['marks']:
            percentage = float(mark['marks'])
            if percentage >= 90:
                grade_point = 10
            elif percentage >= 80:
                grade_point = 9
            elif percentage >= 70:
                grade_point = 8
            elif percentage >= 60:
                grade_point = 7
            elif percentage >= 50:
                grade_point = 6
            elif percentage >= 40:
                grade_point = 5
            else:
                grade_point = 0
            
            total_points += grade_point
            total_subjects += 1
    
    return total_points / total_subjects if total_subjects > 0 else 0.0

@student_bp.route("/dashboard")
def dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        student_id = session.get('user_id')
        
        student = conn.execute(
            "SELECT * FROM users WHERE id = ?", 
            (student_id,)
        ).fetchone()
        
        marks = conn.execute("""
            SELECT subject, marks, semester, created_at
            FROM marks 
            WHERE student_id = ? 
            ORDER BY semester DESC
        """, (student_id,)).fetchall()
        
        # Calculate CGPA
        total_points = 0
        for mark in marks:
            percentage = float(mark['marks'])
            if percentage >= 90: grade = 10
            elif percentage >= 80: grade = 9
            elif percentage >= 70: grade = 8
            elif percentage >= 60: grade = 7
            elif percentage >= 50: grade = 6
            else: grade = 0
            total_points += grade
        
        cgpa = total_points / len(marks) if marks else 0
        
        conn.close()
        
        return render_template("student/dashboard.html", 
                             student=student, 
                             marks=marks,
                             cgpa=round(cgpa, 2))
    except Exception as e:
        print(f"Error: {e}")
        return render_template("student/dashboard.html", student=None, marks=[])

@student_bp.route("/profile")
def profile():
    """Student profile"""
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))
    
    return render_template("student/profile.html")

@student_bp.route("/subjects")
def subjects():
    """Student subjects"""
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))
    
    return render_template("student/subjects.html")

@student_bp.route("/analysis")
def analysis():
    """Performance analysis"""
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))
    
    return render_template("student/analysis.html")

@student_bp.route("/targets")
def targets():
    """Student targets"""
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))
    
    return render_template("student/targets.html")

@student_bp.route("/ask-doubt", methods=["GET", "POST"])
def ask_doubt():
    """Ask a doubt anonymously"""
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))
    
    if request.method == "POST":
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        subject = request.form.get("subject", "").strip()
        doubt = request.form.get("doubt", "").strip()
        
        if not all([department, year, subject, doubt]):
            flash("All fields are required", "error")
            return render_template("student/ask_doubt.html")
        
        try:
            conn = get_db_connection()
            conn.execute("""
                INSERT INTO anonymous_doubts (student_id, department, year, subject, doubt, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'Pending', datetime('now'))
            """, (session.get('user_id'), department, year, subject, doubt))
            conn.commit()
            conn.close()
            
            flash("Your doubt has been submitted successfully!", "success")
            return redirect(url_for('student.my_doubts'))
        except Exception as e:
            print(f"Error submitting doubt: {e}")
            flash("Error submitting doubt", "error")
    
    return render_template("student/ask_doubt.html")

@student_bp.route("/my-doubts")
def my_doubts():
    """View my doubts"""
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))
    
    try:
        conn = get_db_connection()
        # Safely select columns - handle missing replied_at
        try:
            doubts = conn.execute("""
                SELECT id, subject, doubt, 
                       COALESCE(reply, '') as reply,
                       COALESCE(status, 'Pending') as status,
                       COALESCE(created_at, datetime('now')) as created_at,
                       replied_at
                FROM anonymous_doubts
                WHERE student_id = ?
                ORDER BY created_at DESC
            """, (session.get('user_id'),)).fetchall()
        except:
            # Fallback if replied_at missing
            doubts = conn.execute("""
                SELECT id, subject, doubt, 
                       COALESCE(reply, '') as reply,
                       COALESCE(status, 'Pending') as status,
                       COALESCE(created_at, datetime('now')) as created_at
                FROM anonymous_doubts
                WHERE student_id = ?
                ORDER BY created_at DESC
            """, (session.get('user_id'),)).fetchall()
        
        conn.close()
        
        return render_template("student/my_doubts.html", doubts=doubts)
    except Exception as e:
        print(f"Error loading doubts: {e}")
        return render_template("student/my_doubts.html", doubts=[]) 