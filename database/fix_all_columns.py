import sqlite3

def fix_all_columns():
    conn = sqlite3.connect('database/database.db')
    cursor = conn.cursor()
    
    print("🔧 Fixing database columns...")
    
    # 1. Add created_at column to users table if not exists
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        print("✓ Added created_at to users table")
    except sqlite3.OperationalError:
        print("✓ created_at already exists in users")
    
    # 2. Add created_at column to marks table
    try:
        cursor.execute("ALTER TABLE marks ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        print("✓ Added created_at to marks table")
    except sqlite3.OperationalError:
        print("✓ created_at already exists in marks")
    
    # 3. Add semester column to marks table
    try:
        cursor.execute("ALTER TABLE marks ADD COLUMN semester INTEGER DEFAULT 1")
        print("✓ Added semester to marks table")
    except sqlite3.OperationalError:
        print("✓ semester already exists in marks")
    
    # 4. Add replied_at column to anonymous_doubts
    try:
        cursor.execute("ALTER TABLE anonymous_doubts ADD COLUMN replied_at TIMESTAMP")
        print("✓ Added replied_at to anonymous_doubts")
    except sqlite3.OperationalError:
        print("✓ replied_at already exists in anonymous_doubts")
    
    # 5. Add created_at to anonymous_doubts
    try:
        cursor.execute("ALTER TABLE anonymous_doubts ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        print("✓ Added created_at to anonymous_doubts")
    except sqlite3.OperationalError:
        print("✓ created_at already exists in anonymous_doubts")
    
    # 6. Add status to anonymous_doubts
    try:
        cursor.execute("ALTER TABLE anonymous_doubts ADD COLUMN status TEXT DEFAULT 'Pending'")
        print("✓ Added status to anonymous_doubts")
    except sqlite3.OperationalError:
        print("✓ status already exists in anonymous_doubts")
    
    # 7. Add reply to anonymous_doubts
    try:
        cursor.execute("ALTER TABLE anonymous_doubts ADD COLUMN reply TEXT")
        print("✓ Added reply to anonymous_doubts")
    except sqlite3.OperationalError:
        print("✓ reply already exists in anonymous_doubts")
    
    # 8. Create mentor_students table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mentor_students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mentor_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (mentor_id) REFERENCES users(id),
            FOREIGN KEY (student_id) REFERENCES users(id),
            UNIQUE(mentor_id, student_id)
        )
    ''')
    print("✓ mentor_students table verified")
    
    # 9. Create parent_student table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parent_student (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES users(id),
            FOREIGN KEY (student_id) REFERENCES users(id),
            UNIQUE(parent_id, student_id)
        )
    ''')
    print("✓ parent_student table verified")
    
    # 10. Create class_activity table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS class_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER,
            department TEXT,
            year TEXT,
            section TEXT,
            subject TEXT,
            topic TEXT,
            start_time TEXT,
            end_time TEXT,
            activity_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✓ class_activity table verified")
    
    # 11. Update existing users with created_at if NULL
    cursor.execute("UPDATE users SET created_at = datetime('now') WHERE created_at IS NULL")
    print("✓ Updated existing users with created_at")
    
    # 12. Update existing marks with created_at if NULL
    cursor.execute("UPDATE marks SET created_at = datetime('now') WHERE created_at IS NULL")
    print("✓ Updated existing marks with created_at")
    
    # 13. Insert sample data if needed
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'hod'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO users (username, password, role, department, created_at)
            VALUES (?, ?, ?, ?, datetime('now'))
        """, ('hod1', 'hod123', 'hod', 'Computer Science'))
        print("✓ Added HOD user: hod1 / hod123")
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'mentor'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO users (username, password, role, department, created_at)
            VALUES (?, ?, ?, ?, datetime('now'))
        """, ('mentor1', 'mentor123', 'mentor', 'Computer Science'))
        print("✓ Added Mentor user: mentor1 / mentor123")
    
    # 14. Link parent with student
    cursor.execute("SELECT id FROM users WHERE username = 'parent1'")
    parent = cursor.fetchone()
    cursor.execute("SELECT id FROM users WHERE username = 'student1'")
    student = cursor.fetchone()
    
    if parent and student:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO parent_student (parent_id, student_id)
                VALUES (?, ?)
            """, (parent[0], student[0]))
            print("✓ Linked parent1 with student1")
        except:
            pass
    
    # 15. Link mentor with student
    cursor.execute("SELECT id FROM users WHERE username = 'mentor1'")
    mentor = cursor.fetchone()
    cursor.execute("SELECT id FROM users WHERE username = 'student1'")
    student = cursor.fetchone()
    
    if mentor and student:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO mentor_students (mentor_id, student_id)
                VALUES (?, ?)
            """, (mentor[0], student[0]))
            print("✓ Linked mentor1 with student1")
        except:
            pass
    
    conn.commit()
    conn.close()
    
    print("\n✅ All database fixes applied successfully!")

if __name__ == '__main__':
    fix_all_columns()