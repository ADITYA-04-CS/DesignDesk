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
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, designer_id FROM projects LIMIT 1")
        proj = cursor.fetchone()
        pid = proj['id']
        uid = proj['designer_id']
    connection.close()
    
    url = f"http://localhost:3000/api/projects/{pid}/files"
    with open(r"C:\Users\Aditya\.gemini\antigravity\brain\3fb8c952-6da4-4c02-a399-2b504bb12f43\living_room_moodboard_1777824139941.png", "rb") as f:
        files = {'file': ('living_room_moodboard.png', f, 'image/png')}
        data = {'uploader_id': uid}
        response = requests.post(url, files=files, data=data)
        print("Status Code:", response.status_code)
        print("Response Text:", response.text)
except Exception as e:
    print(f"Error: {e}")
