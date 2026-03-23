import sqlite3

def add_hod_mentor_users():
    conn = sqlite3.connect('database/database.db')
    cursor = conn.cursor()
    
    # Add HOD user
    cursor.execute("""
        INSERT OR IGNORE INTO users (username, password, role, department)
        VALUES (?, ?, ?, ?)
    """, ('hod1', 'hod123', 'hod', 'Computer Science'))
    print("Added HOD: hod1 / hod123")
    
    # Add Mentor user
    cursor.execute("""
        INSERT OR IGNORE INTO users (username, password, role, department)
        VALUES (?, ?, ?, ?)
    """, ('mentor1', 'mentor123', 'mentor', 'Computer Science'))
    print("Added Mentor: mentor1 / mentor123")
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    add_hod_mentor_users()