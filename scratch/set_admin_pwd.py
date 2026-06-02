import pymysql
import bcrypt

# DB Config
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app',
    'cursorclass': pymysql.cursors.DictCursor
}

emails = ["adityajangouda@gmail.com", "adityaj2004@gmail.com"]
password = "Admin123"

try:
    salt = bcrypt.gensalt(10)
    password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        for email in emails:
            cursor.execute(
                "UPDATE users SET password_hash = %s WHERE email = %s",
                (password_hash, email)
            )
            connection.commit()
            print(f"Successfully set password to '{password}' for email: {email}")
        
    connection.close()
except Exception as e:
    print(f"Error: {e}")

