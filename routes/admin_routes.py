import sqlite3
import os
from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify
from datetime import datetime
import hashlib

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def admin_required(f):
    """Decorator to check if user is admin"""
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard home"""
    conn = get_db_connection()
    
    total_users = conn.execute("SELECT COUNT(*) as count FROM users").fetchone()['count']
    
    users_by_role = conn.execute("""
        SELECT role, COUNT(*) as count 
        FROM users 
        GROUP BY role
    """).fetchall()
    
    conn.close()
    
    return render_template('admin/dashboard.html', 
                         total_users=total_users,
                         users_by_role=users_by_role)

@admin_bp.route('/manage-users')
@admin_required
def manage_users():
    """Manage users page"""
    conn = get_db_connection()
    
    # Get filter parameters
    role_filter = request.args.get('role', '')
    department_filter = request.args.get('department', '')
    search_query = request.args.get('search', '')
    
    # Base query
    query = "SELECT * FROM users WHERE 1=1"
    params = []
    
    # Apply filters
    if role_filter:
        query += " AND role = ?"
        params.append(role_filter)
    
    if department_filter:
        query += " AND department = ?"
        params.append(department_filter)
    
    if search_query:
        query += " AND username LIKE ?"
        params.append(f'%{search_query}%')
    
    query += " ORDER BY created_at DESC"
    
    # Execute query
    users = conn.execute(query, params).fetchall()
    
    # Get unique departments for filter dropdown
    departments = conn.execute("SELECT DISTINCT department FROM users WHERE department IS NOT NULL AND department != ''").fetchall()
    
    conn.close()
    
    return render_template('admin/manage_users.html', 
                         users=users, 
                         departments=departments,
                         current_role=role_filter,
                         current_department=department_filter,
                         current_search=search_query)

@admin_bp.route('/add-user', methods=['POST'])
@admin_required
def add_user():
    """Add new user"""
    # Get form data
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    role = request.form.get('role', '').strip()
    department = request.form.get('department', '').strip() or None
    year = request.form.get('year', '').strip() or None
    section = request.form.get('section', '').strip() or None
    
    # Validate required fields
    if not username or not password or not role:
        return jsonify({'success': False, 'message': 'Username, password and role are required'}), 400
    
    try:
        conn = get_db_connection()
        
        # Check if username already exists (case insensitive)
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ? COLLATE NOCASE", 
            (username,)
        ).fetchone()
        
        if existing:
            conn.close()
            return jsonify({'success': False, 'message': 'Username already exists'}), 400
        
        # Get current timestamp
        from datetime import datetime
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Insert new user
        conn.execute('''
            INSERT INTO users (username, password, role, department, year, section, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (username, password, role, department, year, section, created_at))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'User added successfully'})
        
    except Exception as e:
        print(f"Add user error: {e}")
        return jsonify({'success': False, 'message': 'Database error occurred'}), 500

@admin_bp.route('/delete-user/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """Delete user by ID"""
    try:
        conn = get_db_connection()
        
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            conn.close()
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        # Don't allow deleting yourself
        if user['username'] == session.get('username'):
            conn.close()
            return jsonify({'success': False, 'message': 'You cannot delete your own account'}), 400
        
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'User deleted successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
@admin_bp.route('/reports')
@admin_required
def reports():
    """Admin reports page"""
    try:
        conn = get_db_connection()
        
        # Get statistics
        total_users = conn.execute("SELECT COUNT(*) as count FROM users").fetchone()['count']
        
        users_by_role = conn.execute("""
            SELECT role, COUNT(*) as count 
            FROM users 
            GROUP BY role
            ORDER BY count DESC
        """).fetchall()
        
        # Recent users (last 5)
        recent_users = conn.execute("""
            SELECT username, role, created_at 
            FROM users 
            ORDER BY created_at DESC 
            LIMIT 5
        """).fetchall()
        
        conn.close()
        
        return render_template('admin/reports.html', 
                             total_users=total_users,
                             users_by_role=users_by_role,
                             recent_users=recent_users)
    except Exception as e:
        print(f"Error: {e}")
        return render_template('admin/reports.html')

@admin_bp.route('/settings')
@admin_required
def settings():
    """Admin settings page"""
    return render_template('admin/settings.html')