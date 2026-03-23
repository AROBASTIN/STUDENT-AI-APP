import sqlite3

def add_missing_columns():
    conn = sqlite3.connect('database/database.db')
    cursor = conn.cursor()
    
    # Add created_at column to marks table if not exists
    try:
        cursor.execute("ALTER TABLE marks ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        print("✓ Added created_at column to marks table")
    except sqlite3.OperationalError:
        print("✓ created_at column already exists in marks table")
    
    # Add semester column if not exists
    try:
        cursor.execute("ALTER TABLE marks ADD COLUMN semester INTEGER DEFAULT 1")
        print("✓ Added semester column to marks table")
    except sqlite3.OperationalError:
        print("✓ semester column already exists in marks table")
    
    # Update existing records with current timestamp if NULL
    cursor.execute("UPDATE marks SET created_at = datetime('now') WHERE created_at IS NULL")
    print("✓ Updated existing marks with current timestamp")
    
    conn.commit()
    conn.close()
    print("\n✅ Database update completed!")

if __name__ == '__main__':
    add_missing_columns()