import sqlite3

def fix_all_tables():
    conn = sqlite3.connect('database/database.db')
    cursor = conn.cursor()
    
    # Add semester column to marks table if not exists
    try:
        cursor.execute("ALTER TABLE marks ADD COLUMN semester INTEGER DEFAULT 1")
        print("✓ Added semester column")
    except sqlite3.OperationalError:
        print("✓ Semester column already exists")
    
    # Create parent_student table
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
    print("✓ parent_student table created")
    
    # Create mentor_students table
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
    print("✓ mentor_students table created")
    
    # Create anonymous_doubts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS anonymous_doubts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            department TEXT,
            year TEXT,
            subject TEXT,
            doubt TEXT,
            reply TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            replied_at TIMESTAMP
        )
    ''')
    print("✓ anonymous_doubts table created")
    
    # Create class_activity table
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
    print("✓ class_activity table created")
    
    # Create student_quality table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_quality (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            teacher_id INTEGER,
            subject TEXT,
            quality TEXT,
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    print("✓ student_quality table created")
    
    # Create teacher_feedback table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS teacher_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            teacher_id INTEGER,
            strengths TEXT,
            weaknesses TEXT,
            suggestions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    print("✓ teacher_feedback table created")
    
    # Insert parent-student mappings
    try:
        # Get user IDs
        cursor.execute("SELECT id FROM users WHERE username = 'parent1'")
        parent1 = cursor.fetchone()
        cursor.execute("SELECT id FROM users WHERE username = 'student1'")
        student1 = cursor.fetchone()
        
        if parent1 and student1:
            cursor.execute('''
                INSERT OR IGNORE INTO parent_student (parent_id, student_id)
                VALUES (?, ?)
            ''', (parent1[0], student1[0]))
            print("✓ Linked parent1 with student1")
    except Exception as e:
        print(f"Error linking parent: {e}")
    
    # Insert mentor-student mappings
    try:
        cursor.execute("SELECT id FROM users WHERE username = 'mentor1'")
        mentor1 = cursor.fetchone()
        cursor.execute("SELECT id FROM users WHERE username = 'student1'")
        student1 = cursor.fetchone()
        
        if mentor1 and student1:
            cursor.execute('''
                INSERT OR IGNORE INTO mentor_students (mentor_id, student_id)
                VALUES (?, ?)
            ''', (mentor1[0], student1[0]))
            print("✓ Linked mentor1 with student1")
    except Exception as e:
        print(f"Error linking mentor: {e}")
    
    # Add sample marks if none exist
    cursor.execute("SELECT COUNT(*) FROM marks")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT id FROM users WHERE username = 'student1'")
        student = cursor.fetchone()
        if student:
            sample_marks = [
                (student[0], 'Mathematics', 85, 1),
                (student[0], 'Physics', 78, 1),
                (student[0], 'Chemistry', 82, 1),
                (student[0], 'Computer Science', 91, 2),
            ]
            cursor.executemany('''
                INSERT INTO marks (student_id, subject, marks, semester)
                VALUES (?, ?, ?, ?)
            ''', sample_marks)
            print("✓ Added sample marks")
    
    conn.commit()
    conn.close()
    print("\n✅ All database fixes applied successfully!")

if __name__ == '__main__':
    fix_all_tables()