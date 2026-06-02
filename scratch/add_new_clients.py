import os
import uuid
import json
import urllib.request
from urllib.parse import quote
import pymysql
import bcrypt
import glob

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

# Upload Directory
UPLOAD_DIR = r"d:\MY PROJECT\SEM 2\flask_backend\static\uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# List of new clients and their inquiries
clients_data = [
    {
        'first_name': 'Shruti',
        'last_name': 'Patil',
        'email': 'shruti.patil@gmail.com',
        'phone': '+91 98765 43210',
        'inquiry': {
            'name': 'Scandinavian Minimalist Salon',
            'type': 'Living Room',
            'location': 'Pune, Maharashtra',
            'budget': '₹4,50,000',
            'timeline': '4-6 Weeks',
            'vision': 'A warm minimalist living room combining natural light oak, soft boucle textures, and dynamic arched shelving for a cozy aesthetic.',
            'prompt': 'Warm Scandinavian minimalist living room, natural light oak wood, boucle armchair, arch shelves, cozy and bright, architectural digest style'
        }
    },
    {
        'first_name': 'Pratiksha',
        'last_name': 'Redekar',
        'email': 'pratiksha.redekar@gmail.com',
        'phone': '+91 87654 32109',
        'inquiry': {
            'name': 'Industrial Glass Loft',
            'type': 'Home Office',
            'location': 'Mumbai, Maharashtra',
            'budget': '₹3,80,000',
            'timeline': '3-5 Weeks',
            'vision': 'A sleek industrial home office with exposed brickwork, black steel-framed windows, and warm leather accents for a bold creative space.',
            'prompt': 'Modern industrial home office, exposed red brick wall, black steel frame desk, cognac leather chair, warm lighting, moody architectural interior photography'
        }
    },
    {
        'first_name': 'Shrutika',
        'last_name': 'Rajput',
        'email': 'shrutika.rajput@gmail.com',
        'phone': '+91 76543 21098',
        'inquiry': {
            'name': 'Boho Chic Bedroom Sanctuary',
            'type': 'Master Bedroom',
            'location': 'Kolhapur, Maharashtra',
            'budget': '₹5,20,000',
            'timeline': '6-8 Weeks',
            'vision': 'A dreamy bohemian bedroom sanctuary featuring rattan lighting fixtures, layered linen bedding, and a customized vertical macrame wall accent.',
            'prompt': 'Boho chic cozy master bedroom, rattan pendant lights, white linen bedding, indoor plants, macrame wall hanging, warm natural sun rays, high end design'
        }
    },
    {
        'first_name': 'Sujay',
        'last_name': 'Kumbhar',
        'email': 'sujay.kumbhar@gmail.com',
        'phone': '+91 65432 10987',
        'inquiry': {
            'name': 'Japanese Zen Study',
            'type': 'Study Room',
            'location': 'Sangli, Maharashtra',
            'budget': '₹3,50,000',
            'timeline': '4-5 Weeks',
            'vision': 'A peaceful Japandi style study space featuring clean low-profile furniture, tatami mats, and shoji-inspired screens for ultimate focus.',
            'prompt': 'Japandi style study room, minimalist low profile walnut desk, tatami mat, shoji paper screen, bonsai tree, tranquil zen atmosphere, modern high-end'
        }
    },
    {
        'first_name': 'Harshvardhan',
        'last_name': 'Kudalkar',
        'email': 'harshvardhan.k@gmail.com',
        'phone': '+91 99887 76655',
        'inquiry': {
            'name': 'Modern Emerald Lounge',
            'type': 'Entertainment Room',
            'location': 'Goa',
            'budget': '₹8,50,000',
            'timeline': '8-10 Weeks',
            'vision': 'A luxurious lounge room showcasing bold deep emerald green walls, gold brass linear details, and a dark marble bar counter with high stools.',
            'prompt': 'Luxury moody entertainment room lounge, deep emerald green painted walls, gold brass trim, sleek dark marble bar, velvet sofa, elegant home theater style'
        }
    },
    {
        'first_name': 'Pavan',
        'last_name': 'Thorvat',
        'email': 'pavan.thorvat@gmail.com',
        'phone': '+91 88776 65544',
        'inquiry': {
            'name': 'Monochrome Concrete Studio',
            'type': 'Studio Apartment',
            'location': 'Bangalore, Karnataka',
            'budget': '₹6,00,000',
            'timeline': '5-7 Weeks',
            'vision': 'A micro studio apartment featuring textured raw concrete finishes, hidden space-saving wall beds, and integrated smart LED strip lighting.',
            'prompt': 'Ultra modern monochrome studio apartment, raw microcement walls, custom minimalist hidden furniture, built in warm led strip lights, clean architectural layout'
        }
    }
]

def download_moodboard(prompt, name_prefix):
    # Check if file already exists
    pattern = os.path.join(UPLOAD_DIR, f"{name_prefix.lower()}_moodboard_*.jpg")
    existing_files = glob.glob(pattern)
    if existing_files:
        rel_path = f"static/uploads/{os.path.basename(existing_files[0])}"
        print(f"Using already existing moodboard: {rel_path}")
        return rel_path

    try:
        print(f"Generating and downloading moodboard for '{name_prefix}'...")
        encoded_prompt = quote(prompt)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=600&nologo=true"
        
        filename = f"{name_prefix.lower()}_moodboard_{uuid.uuid4().hex[:6]}.jpg"
        filepath = os.path.join(UPLOAD_DIR, filename)
        
        req = urllib.request.Request(
            image_url, 
            data=None, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        with urllib.request.urlopen(req, timeout=10) as response, open(filepath, 'wb') as out_file:
            out_file.write(response.read())
            
        print(f"Downloaded moodboard to: static/uploads/{filename}")
        return f"static/uploads/{filename}"
    except Exception as e:
        print(f"Failed to download moodboard for {name_prefix} due to: {e}. Proceeding without image.")
        return None

try:
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        for c in clients_data:
            print(f"\nProcessing {c['first_name']} {c['last_name']}...")
            
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (c['email'],))
            existing_user = cursor.fetchone()
            
            if existing_user:
                client_id = existing_user['id']
                print(f"User already exists with ID: {client_id}")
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
                print(f"Created new user with ID: {client_id}")
            
            # Now generate/download the reference image/moodboard
            inq = c['inquiry']
            img_path = download_moodboard(inq['prompt'], f"{c['first_name']}_{c['last_name']}")
            images_json = json.dumps([img_path]) if img_path else None
            
            # Check if this inquiry already exists
            cursor.execute("SELECT id FROM inquiries WHERE client_id = %s AND name = %s", (client_id, inq['name']))
            existing_inq = cursor.fetchone()
            
            if existing_inq:
                print(f"Inquiry '{inq['name']}' already exists.")
            else:
                inq_id = str(uuid.uuid4())[:8]
                cursor.execute(
                    """INSERT INTO inquiries 
                       (id, client_id, designer_id, name, type, location, budget, timeline, vision, images, status) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')""",
                    (inq_id, client_id, DESIGNER_ID, inq['name'], inq['type'], inq['location'], inq['budget'], inq['timeline'], inq['vision'], images_json)
                )
                print(f"Successfully inserted inquiry '{inq['name']}' (ID: {inq_id}) as Pending.")
                
        connection.commit()
        print("\nAll operations committed successfully!")
        
    connection.close()
except Exception as e:
    print(f"Error executing database script: {e}")
