import sqlite3

def check_table():
    conn = sqlite3.connect('database/database.db')
    cursor = conn.cursor()
    
    # Check marks table columns
    cursor.execute("PRAGMA table_info(marks)")
    columns = cursor.fetchall()
    
    print("Marks table columns:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Check if there's any data
    cursor.execute("SELECT COUNT(*) FROM marks")
    count = cursor.fetchone()[0]
    print(f"\nTotal marks records: {count}")
    
    conn.close()

if __name__ == '__main__':
    check_table()