import requests
import pymysql

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app',
    'cursorclass': pymysql.cursors.DictCursor
}

try:
    # 1. Fetch a valid project and user from database
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, designer_id FROM projects LIMIT 1")
        proj = cursor.fetchone()
    connection.close()

    if not proj:
        print("Error: No projects found in database to run upload test.")
    else:
        project_id = proj['id']
        uploader_id = proj['designer_id']
        url = f"http://localhost:3000/api/projects/{project_id}/files"

        print(f"Uploading file for Project: {project_id}, Uploader: {uploader_id}...")
        with open(r"C:\Users\Aditya\.gemini\antigravity\brain\3fb8c952-6da4-4c02-a399-2b504bb12f43\living_room_moodboard_1777824139941.png", "rb") as f:
            files = {'file': ('living_room_moodboard.png', f, 'image/png')}
            data = {'uploader_id': uploader_id}
            response = requests.post(url, files=files, data=data)
            print("Status Code:", response.status_code)
            print("Response Text:", response.text)
except Exception as e:
    print(f"Error: {e}")

