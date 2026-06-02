import uuid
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

# Target designer ID (Aditya the Admin)
DESIGNER_ID = 17

# List of additional clients and simplified inquiries
more_clients = [
    {
        'first_name': 'Prabhas',
        'last_name': 'More',
        'email': 'prabhas.more@gmail.com',
        'phone': '+91 91234 56789',
        'inquiry': {
            'name': 'Modern Living Room',
            'type': 'Living Room',
            'location': 'Kolhapur, Maharashtra',
            'budget': '₹3,00,000',
            'timeline': '4 Weeks',
            'vision': 'A warm and inviting living room layout with clean colors and minimal wooden furniture.'
        }
    },
    {
        'first_name': 'Charul',
        'last_name': 'Wadekar',
        'email': 'charul.wadekar@gmail.com',
        'phone': '+91 92345 67890',
        'inquiry': {
            'name': 'Compact Kitchen',
            'type': 'Kitchen',
            'location': 'Pune, Maharashtra',
            'budget': '₹2,50,000',
            'timeline': '3 Weeks',
            'vision': 'A highly functional modular kitchen layout with maximum storage space and light green cabinets.'
        }
    },
    {
        'first_name': 'Aditya',
        'last_name': 'Mirajkar',
        'email': 'aditya.mirajkar@gmail.com',
        'phone': '+91 93456 78901',
        'inquiry': {
            'name': 'Sleek Bedroom',
            'type': 'Master Bedroom',
            'location': 'Sangli, Maharashtra',
            'budget': '₹2,80,000',
            'timeline': '4 Weeks',
            'vision': 'A cozy bedroom design featuring a queen bed, simple wardrobe, and neutral colored walls.'
        }
    },
    {
        'first_name': 'Rohan',
        'last_name': 'Durgule',
        'email': 'rohan.durgule@gmail.com',
        'phone': '+91 94567 89012',
        'inquiry': {
            'name': 'Home Office Corner',
            'type': 'Study Room',
            'location': 'Satara, Maharashtra',
            'budget': '₹1,50,000',
            'timeline': '2 Weeks',
            'vision': 'A neat and quiet home office corner with a spacious desk, ergonomic chair, and good lighting.'
        }
    },
    {
        'first_name': 'Rutuja',
        'last_name': 'Bahirshet',
        'email': 'rutuja.bahirshet@gmail.com',
        'phone': '+91 95678 90123',
        'inquiry': {
            'name': 'Small Balcony Oasis',
            'type': 'Terrace Garden',
            'location': 'Mumbai, Maharashtra',
            'budget': '₹80,000',
            'timeline': '2 Weeks',
            'vision': 'A green balcony garden with wooden deck flooring, small seating coffee table, and vertical hanging pots.'
        }
    }
]

try:
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        for c in more_clients:
            print(f"Processing {c['first_name']} {c['last_name']}...")
            
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (c['email'],))
            existing_user = cursor.fetchone()
            
            if existing_user:
                client_id = existing_user['id']
                print(f"  User already exists with ID: {client_id}")
            else:
                # Hash standard password 'Client123!'
                password = 'Client123!'
                salt = bcrypt.gensalt(10)
                password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
                
                # Insert User
                cursor.execute(
                    "INSERT INTO users (first_name, last_name, email, phone, password_hash, role) VALUES (%s, %s, %s, %s, %s, 'user')",
                    (c['first_name'], c['last_name'], c['email'], c['phone'], password_hash)
                )
                client_id = cursor.lastrowid
                print(f"  Created new user with ID: {client_id}")
            
            # Check if this inquiry already exists
            inq = c['inquiry']
            cursor.execute("SELECT id FROM inquiries WHERE client_id = %s AND name = %s", (client_id, inq['name']))
            existing_inq = cursor.fetchone()
            
            if existing_inq:
                print(f"  Inquiry '{inq['name']}' already exists.")
            else:
                inq_id = str(uuid.uuid4())[:8]
                cursor.execute(
                    """INSERT INTO inquiries 
                       (id, client_id, designer_id, name, type, location, budget, timeline, vision, images, status) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NULL, 'Pending')""",
                    (inq_id, client_id, DESIGNER_ID, inq['name'], inq['type'], inq['location'], inq['budget'], inq['timeline'], inq['vision'])
                )
                print(f"  Successfully inserted pending inquiry '{inq['name']}' (ID: {inq_id}).")
                
        connection.commit()
        print("\nAll new operations committed successfully!")
        
    connection.close()
except Exception as e:
    print(f"Error: {e}")
