print("Script start")
try:
    import pymysql
    print("PyMySQL imported")
    print("Attempting connect...")
    
    conn = pymysql.connect(
        host='localhost',
        user='root',
        password='12345',
        database='vehicle_rental',
        connect_timeout=5
    )
    print("connect() called")
    print("✓ Connected successfully to MySQL from Python!")
    
    # Test a simple query
    cursor = conn.cursor()
    cursor.execute("SELECT DATABASE();")
    result = cursor.fetchone()
    print(f"Current database: {result[0]}")
    
    conn.close()
except Exception as e:
    print("✗ ERROR:", e)
print("Script end")
