import sqlite3

def add_mentor_mapping():
    conn = sqlite3.connect('database/database.db')
    cursor = conn.cursor()
    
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
    print("✓ mentor_students table created/verified")
    
    # Get mentor and student IDs
    cursor.execute("SELECT id FROM users WHERE username = 'mentor1'")
    mentor = cursor.fetchone()
    
    cursor.execute("SELECT id FROM users WHERE username IN ('student1', 'student2')")
    students = cursor.fetchall()
    
    if mentor and students:
        for student in students:
            try:
                cursor.execute("""
                    INSERT OR IGNORE INTO mentor_students (mentor_id, student_id)
                    VALUES (?, ?)
                """, (mentor[0], student[0]))
                print(f"✓ Assigned student {student[0]} to mentor {mentor[0]}")
            except Exception as e:
                print(f"Error assigning: {e}")
    
    conn.commit()
    conn.close()
    print("\n✅ Mentor-student assignments completed!")

if __name__ == '__main__':
    add_mentor_mapping()