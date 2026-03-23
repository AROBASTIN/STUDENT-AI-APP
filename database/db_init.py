import sqlite3

def init_database():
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
    
    # Create marks table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            marks REAL NOT NULL,
            semester INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Create parent_student mapping table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parent_student (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(parent_id, student_id)
        )
    ''')
    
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
        except Exception as e:
            print(f"Error inserting {username}: {e}")
    
    # Get user IDs for parent-student mapping
    cursor.execute("SELECT id FROM users WHERE username = 'student1'")
    student1_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT id FROM users WHERE username = 'student2'")
    student2_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT id FROM users WHERE username = 'parent1'")
    parent1_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT id FROM users WHERE username = 'parent2'")
    parent2_id = cursor.fetchone()[0]
    
    # Insert parent-student mappings
    try:
        cursor.execute('''
            INSERT OR IGNORE INTO parent_student (parent_id, student_id)
            VALUES (?, ?)
        ''', (parent1_id, student1_id))
        
        cursor.execute('''
            INSERT OR IGNORE INTO parent_student (parent_id, student_id)
            VALUES (?, ?)
        ''', (parent2_id, student2_id))
    except Exception as e:
        print(f"Error inserting parent-student mapping: {e}")
    
    conn.commit()
    conn.close()
    print("Database initialized successfully with parent-student mapping!")

if __name__ == '__main__':
    init_database()