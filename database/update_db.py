import sqlite3

def update_database():
    conn = sqlite3.connect('database/database.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            department TEXT,
            year INTEGER,
            section TEXT,
            cgpa REAL DEFAULT 0.0,
            risk_level TEXT DEFAULT 'Medium',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("Users table verified")
    
    # Create marks table with semester column
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            marks REAL NOT NULL,
            semester INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    print("Marks table verified")
    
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
    print("Class activity table verified")
    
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
    print("Parent-student table verified")
    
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
    print("Anonymous doubts table verified")
    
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
    print("Student quality table verified")
    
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
    print("Teacher feedback table verified")
    
    # Create note_folders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS note_folders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("Note folders table verified")
    
    # Create notes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folder_id INTEGER,
            title TEXT NOT NULL,
            file_path TEXT,
            link TEXT,
            description TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (folder_id) REFERENCES note_folders(id)
        )
    ''')
    print("Notes table verified")
    
    # Insert test users
    test_users = [
        ('admin', 'admin123', 'admin', 'IT', None, None),
        ('teacher1', 'teacher123', 'teacher', 'Computer Science', None, None),
        ('student1', 'student123', 'student', 'Computer Science', 2, 'A'),
        ('student2', 'student456', 'student', 'Computer Science', 1, 'B'),
        ('parent1', 'parent123', 'parent', None, None, None),
        ('parent2', 'parent456', 'parent', None, None, None),
    ]
    
    for username, password, role, dept, year, section in test_users:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, password, role, department, year, section)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (username, password, role, dept, year, section))
            print(f"Added user: {username}")
        except Exception as e:
            print(f"Error adding {username}: {e}")
    
    # Get user IDs for parent-student mapping
    cursor.execute("SELECT id FROM users WHERE username = 'student1'")
    student1 = cursor.fetchone()
    cursor.execute("SELECT id FROM users WHERE username = 'student2'")
    student2 = cursor.fetchone()
    cursor.execute("SELECT id FROM users WHERE username = 'parent1'")
    parent1 = cursor.fetchone()
    cursor.execute("SELECT id FROM users WHERE username = 'parent2'")
    parent2 = cursor.fetchone()
    
    # Insert parent-student mappings
    if student1 and parent1:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO parent_student (parent_id, student_id)
                VALUES (?, ?)
            ''', (parent1[0], student1[0]))
            print("Linked parent1 with student1")
        except Exception as e:
            print(f"Error linking parent1: {e}")
    
    if student2 and parent2:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO parent_student (parent_id, student_id)
                VALUES (?, ?)
            ''', (parent2[0], student2[0]))
            print("Linked parent2 with student2")
        except Exception as e:
            print(f"Error linking parent2: {e}")
    
    # Insert default note folder
    cursor.execute("SELECT COUNT(*) FROM note_folders")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO note_folders (name, description) VALUES (?, ?)", 
                      ("General", "General study materials and resources"))
        print("Default note folder created")
    
    conn.commit()
    conn.close()
    print("\n✅ Database update completed successfully!")

if __name__ == '__main__':
    update_database()