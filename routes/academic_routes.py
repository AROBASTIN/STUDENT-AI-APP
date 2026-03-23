import sqlite3
import os
from flask import Blueprint, render_template, session, redirect, url_for, flash, request

academic_bp = Blueprint("academic", __name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@academic_bp.route("/add-marks", methods=["GET", "POST"])
def add_marks():
    """Add marks for students (Teacher/Admin only)"""
    if session.get('role') not in ['teacher', 'admin']:
        flash("Access denied")
        return redirect(url_for('auth.login'))
    
    if request.method == "POST":
        student_id = request.form.get("student_id")
        subject = request.form.get("subject")
        marks = request.form.get("marks")
        semester = request.form.get("semester", 1)  # Default semester to 1
        
        if not all([student_id, subject, marks]):
            flash("Student, Subject and Marks are required", "error")
            return redirect(url_for('academic.add_marks'))
        
        try:
            conn = get_db_connection()
            
            # Simple insert without created_at
            conn.execute("""
                INSERT INTO marks (student_id, subject, marks, semester)
                VALUES (?, ?, ?, ?)
            """, (student_id, subject, marks, semester))
            
            conn.commit()
            conn.close()
            
            flash(f"Marks added successfully for student!", "success")
            return redirect(url_for('academic.add_marks'))
            
        except Exception as e:
            print(f"Error: {e}")
            flash(f"Error adding marks: {str(e)}", "error")
            return redirect(url_for('academic.add_marks'))
    
    # GET request - show the form
    try:
        conn = get_db_connection()
        students = conn.execute("""
            SELECT id, username, department, year, section 
            FROM users 
            WHERE role = 'student' 
            ORDER BY username
        """).fetchall()
        conn.close()
        
        return render_template("add_marks.html", students=students)
    except Exception as e:
        print(f"Error loading students: {e}")
        flash("Error loading student list", "error")
        return render_template("add_marks.html", students=[])