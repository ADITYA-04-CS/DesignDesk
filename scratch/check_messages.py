import pymysql

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app',
    'cursorclass': pymysql.cursors.DictCursor
}

try:
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        cursor.execute("DESCRIBE messages")
        print("Table 'messages' structure:")
        for row in cursor.fetchall():
            print(row)
            
        cursor.execute("SELECT * FROM messages LIMIT 5")
        print("\nLast 5 messages:")
        for row in cursor.fetchall():
            print(row)
            
        cursor.execute("SELECT * FROM projects LIMIT 5")
        print("\nLast 5 projects:")
        for row in cursor.fetchall():
            print(row)

    connection.close()
except Exception as e:
    print(f"Error: {e}")
