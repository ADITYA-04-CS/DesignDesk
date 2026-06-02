import pymysql
import json

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app',
    'cursorclass': pymysql.cursors.DictCursor
}

def fetch_schema():
    connection = pymysql.connect(**db_config)
    schema_info = {}
    
    try:
        with connection.cursor() as cursor:
            # Get list of tables
            cursor.execute("SHOW TABLES")
            tables = [list(row.values())[0] for row in cursor.fetchall()]
            
            for table in tables:
                print(f"Fetching structure for table: {table}")
                
                # Fetch column details
                cursor.execute(f"DESCRIBE `{table}`")
                columns = cursor.fetchall()
                
                # Fetch foreign keys for this table
                fk_query = """
                    SELECT 
                        COLUMN_NAME, 
                        REFERENCED_TABLE_NAME, 
                        REFERENCED_COLUMN_NAME 
                    FROM 
                        INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
                    WHERE 
                        TABLE_SCHEMA = %s 
                        AND TABLE_NAME = %s 
                        AND REFERENCED_TABLE_NAME IS NOT NULL
                """
                cursor.execute(fk_query, (db_config['database'], table))
                fkeys = cursor.fetchall()
                
                schema_info[table] = {
                    'columns': columns,
                    'foreign_keys': fkeys
                }
                
        # Save to JSON
        with open("scratch/db_schema.json", "w") as f:
            json.dump(schema_info, f, indent=4, default=str)
            
        print("Schema successfully fetched and saved to scratch/db_schema.json")
        
    finally:
        connection.close()

if __name__ == "__main__":
    fetch_schema()
