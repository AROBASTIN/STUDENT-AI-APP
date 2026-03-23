import sqlite3

def add_created_at_column():
    try:
        conn = sqlite3.connect('database/database.db')
        cursor = conn.cursor()
        
        # Check if created_at column exists
        cursor.execute("PRAGMA table_info(marks)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'created_at' not in columns:
            print("Adding created_at column to marks table...")
            cursor.execute("ALTER TABLE marks ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
            print("✓ created_at column added successfully!")
        else:
            print("✓ created_at column already exists")
        
        # Check if semester column exists
        if 'semester' not in columns:
            print("Adding semester column to marks table...")
            cursor.execute("ALTER TABLE marks ADD COLUMN semester INTEGER DEFAULT 1")
            print("✓ semester column added successfully!")
        else:
            print("✓ semester column already exists")
        
        conn.commit()
        conn.close()
        
        print("\n✅ Database update completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    add_created_at_column()