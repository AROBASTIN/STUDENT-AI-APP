import sqlite3
import os
from flask import Blueprint, render_template, request, session, redirect, url_for, flash
import hashlib

auth_bp = Blueprint("auth", __name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        role = request.form.get("role", "").strip()

        if not username or not password or not role:
            return render_template("login.html", error="All fields are required")

        try:
            conn = get_db_connection()
            user = conn.execute("""
                SELECT * FROM users WHERE username = ? AND password = ?
            """, (username, password)).fetchone()
            conn.close()

            if user and user['role'] == role:
                session.clear()
                session['user_id'] = user['id']
                session['username'] = username
                session['role'] = role
                session['logged_in'] = True
                session['department'] = user['department']
                
                if role == 'student':
                    session['student_id'] = user['id']
                elif role == 'parent':
                    try:
                        conn = get_db_connection()
                        children = conn.execute("""
                            SELECT u.id, u.username, u.department, u.year, u.section, u.cgpa, u.risk_level
                            FROM users u
                            INNER JOIN parent_student ps ON u.id = ps.student_id
                            WHERE ps.parent_id = ?
                        """, (user['id'],)).fetchall()
                        session['children'] = [dict(child) for child in children]
                        conn.close()
                    except Exception as e:
                        print(f"Parent table error: {e}")
                        session['children'] = []
                
                # Redirect based on role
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
                    return redirect(url_for('auth.login'))
            else:
                return render_template("login.html", error="Invalid username, password, or role")
                
        except Exception as e:
            print(f"Login error: {e}")
            return render_template("login.html", error="Login failed")

    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('auth.login'))