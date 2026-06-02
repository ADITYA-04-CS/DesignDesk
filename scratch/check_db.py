import pymysql

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'cursorclass': pymysql.cursors.DictCursor
}

try:
    connection = pymysql.connect(**db_config)
    print("Successfully connected to MySQL!")
    with connection.cursor() as cursor:
        cursor.execute("SHOW DATABASES")
        databases = [db['Database'] for db in cursor.fetchall()]
        print(f"Databases: {databases}")
        
        if 'db_workbench_app' in databases:
            print("Database 'db_workbench_app' exists.")
            connection.select_db('db_workbench_app')
            cursor.execute("SHOW TABLES")
            tables = [list(table.values())[0] for table in cursor.fetchall()]
            print(f"Tables in 'db_workbench_app': {tables}")
        else:
            print("Database 'db_workbench_app' does NOT exist.")
            
    connection.close()
except Exception as e:
    print(f"Error: {e}")
