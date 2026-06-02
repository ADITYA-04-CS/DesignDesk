import os
import shutil
import pymysql
import uuid

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app',
    'cursorclass': pymysql.cursors.DictCursor
}

source_img = r"C:\Users\Aditya\.gemini\antigravity\brain\3fb8c952-6da4-4c02-a399-2b504bb12f43\living_room_moodboard_1777824139941.png"
upload_dir = r"d:\MY PROJECT\SEM 2\flask_backend\static\uploads"
os.makedirs(upload_dir, exist_ok=True)

filename = f"{uuid.uuid4()}_living_room_moodboard.png"
dest_img = os.path.join(upload_dir, filename)

shutil.copy(source_img, dest_img)

db_filepath = f"static/uploads/{filename}"

try:
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, designer_id FROM projects LIMIT 1")
        proj = cursor.fetchone()
        if proj:
            pid = proj['id']
            uid = proj['designer_id']
            cursor.execute("INSERT INTO files (project_id, uploader_id, filename, filepath) VALUES (%s, %s, %s, %s)", (pid, uid, 'living_room_moodboard.png', db_filepath))
            connection.commit()
            print(f"Successfully injected demo moodboard for project {pid}.")
        else:
            print("No projects found to inject demo.")
    connection.close()
except Exception as e:
    print(f"Error: {e}")
