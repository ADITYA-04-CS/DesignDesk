import pymysql

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app'
}

try:
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        cursor.execute("ALTER TABLE users ADD COLUMN avatar_path VARCHAR(255) NULL")
        connection.commit()
        print("Successfully added avatar_path to users table.")
    connection.close()
except Exception as e:
    print(f"Error: {e}")
