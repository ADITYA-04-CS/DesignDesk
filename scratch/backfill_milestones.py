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
        projects = cursor.fetchall()
        
        default_milestones = [
            "Initial Consultation",
            "Concept & Layout",
            "Material Selection",
            "Procurement",
            "Execution"
        ]
        
        for p in projects:
            # check if they already have milestones
            cursor.execute("SELECT count(*) as c FROM milestones WHERE project_id = %s", (p['id'],))
            if cursor.fetchone()['c'] == 0:
                for idx, m_title in enumerate(default_milestones):
                    # just roughly sync completed state based on current project progress maybe? We can assume first few are done
                    cursor.execute("INSERT INTO milestones (project_id, title) VALUES (%s, %s)", (p['id'], m_title))
        connection.commit()
        print("Successfully backfilled milestones for existing projects.")
    connection.close()
except Exception as e:
    print(f"Error: {e}")
