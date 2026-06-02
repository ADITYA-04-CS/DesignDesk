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
        cursor.execute("SELECT id FROM projects")
        print("Projects:", cursor.fetchall())
        cursor.execute("SELECT id FROM users")
        print("Users:", cursor.fetchall())
    connection.close()
except Exception as e:
    print(f"Error: {e}")
