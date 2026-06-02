import shutil
import os
import json
import pymysql

# Files generated in the brain directory
brain_dir = r"C:\Users\Aditya\.gemini\antigravity\brain\ccfa2adc-bf96-44ff-857c-21ffc9f3d3d2"
dest_dir = r"d:\MY PROJECT\SEM 2\flask_backend\static\uploads"

files_to_copy = [
    {
        'src': os.path.join(brain_dir, "sujay_kumbhar_moodboard_1780201505787.png"),
        'dest': os.path.join(dest_dir, "sujay_kumbhar_moodboard.png"),
        'db_path': "static/uploads/sujay_kumbhar_moodboard.png",
        'inquiry_id': "617c6965"
    },
    {
        'src': os.path.join(brain_dir, "harshvardhan_kudalkar_moodboard_1780201528581.png"),
        'dest': os.path.join(dest_dir, "harshvardhan_kudalkar_moodboard.png"),
        'db_path': "static/uploads/harshvardhan_kudalkar_moodboard.png",
        'inquiry_id': "ce22ca61"
    },
    {
        'src': os.path.join(brain_dir, "pavan_thorvat_moodboard_1780201549286.png"),
        'dest': os.path.join(dest_dir, "pavan_thorvat_moodboard.png"),
        'db_path': "static/uploads/pavan_thorvat_moodboard.png",
        'inquiry_id': "b49a4a6f"
    }
]

# DB Config
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app',
    'cursorclass': pymysql.cursors.DictCursor
}

try:
    # 1. Copy Files
    for item in files_to_copy:
        if os.path.exists(item['src']):
            shutil.copy(item['src'], item['dest'])
            print(f"Copied {os.path.basename(item['src'])} -> {os.path.basename(item['dest'])}")
        else:
            print(f"Source file not found: {item['src']}")

    # 2. Update Database
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        for item in files_to_copy:
            images_json = json.dumps([item['db_path']])
            cursor.execute(
                "UPDATE inquiries SET images = %s WHERE id = %s",
                (images_json, item['inquiry_id'])
            )
            print(f"Updated database entry for inquiry {item['inquiry_id']} with image: {item['db_path']}")
        
        connection.commit()
        print("Database transaction committed successfully!")
        
    connection.close()

except Exception as e:
    print(f"Error: {e}")
