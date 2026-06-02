from flask import Flask, request, jsonify, send_from_directory
import os
from flask_cors import CORS
import pymysql
import bcrypt

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*", "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"], "allow_headers": ["Content-Type", "Authorization"]}})

from werkzeug.utils import secure_filename
import uuid

UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

AVATAR_FOLDER = os.path.join(app.root_path, 'static', 'avatars')
os.makedirs(AVATAR_FOLDER, exist_ok=True)
app.config['AVATAR_FOLDER'] = AVATAR_FOLDER

# Database Configuration
# In production, we'll read from environment variables; otherwise, fallback to your local MySQL defaults
db_config = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', '721200404'), 
    'database': os.environ.get('DB_NAME', 'db_workbench_app'),
    'port': int(os.environ.get('DB_PORT', 3306)),
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**db_config)

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    first_name = data.get('firstName')
    last_name = data.get('lastName')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    role = data.get('role')

    if not first_name or not email or not password or not role:
        return jsonify({'error': 'Please provide all required fields.'}), 400

    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Check if user already exists
            cursor.execute('SELECT id FROM users WHERE email = %s', (email,))
            if cursor.fetchone():
                return jsonify({'error': 'Email already exists.'}), 409

            # Hash password
            # bcrypt expects bytes for both password and salt
            salt = bcrypt.gensalt(10)
            password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

            # Insert user into database
            sql = '''INSERT INTO users (first_name, last_name, email, phone, password_hash, role) 
                     VALUES (%s, %s, %s, %s, %s, %s)'''
            cursor.execute(sql, (first_name, last_name, email, phone, password_hash, role))
            connection.commit()
            
            user_id = cursor.lastrowid
            
        return jsonify({'message': 'User registered successfully!', 'userId': user_id}), 201
        
    except pymysql.Error as db_err:
        print('Database Error:', db_err)
        return jsonify({'error': 'Database error occurred.'}), 500
    except Exception as e:
        print('Registration Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Please provide email and password.'}), 400

    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Find user by email
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()
            
            if not user:
                return jsonify({'error': 'Invalid email or password.'}), 401
                
            # Verify password
            # bcrypt.checkpw requires bytes
            is_valid = bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8'))
            
            if not is_valid:
                return jsonify({'error': 'Invalid email or password.'}), 401

            # Return user info
            return jsonify({
                'message': 'Login successful!',
                'user': {
                    'id': user['id'],
                    'firstName': user['first_name'],
                    'lastName': user['last_name'],
                    'email': user['email'],
                    'role': user['role'],
                    'avatar_path': user['avatar_path']
                }
            }), 200

    except pymysql.Error as db_err:
        print('Database Error:', db_err)
        return jsonify({'error': 'Database error occurred.'}), 500
    except Exception as e:
        print('Login Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/users/<int:user_id>', methods=['PATCH'])
def update_user(user_id):
    data = request.get_json()
    first_name = data.get('firstName')
    last_name = data.get('lastName')

    if not first_name:
        return jsonify({'error': 'First name is required'}), 400

    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = 'UPDATE users SET first_name = %s, last_name = %s WHERE id = %s'
            cursor.execute(sql, (first_name, last_name, user_id))
            connection.commit()
            return jsonify({'success': True, 'message': 'Profile updated successfully'}), 200
    except Exception as e:
        print('Update User Error:', e)
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/messages', methods=['GET'])
def get_messages():
    project_id = request.args.get('project_id')
    if not project_id:
        return jsonify({'error': 'Missing project_id'}), 400

    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = '''
                SELECT m.id, m.text, m.created_at, m.sender_id, u.first_name, u.role
                FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE m.project_id = %s
                ORDER BY m.created_at ASC
            '''
            cursor.execute(sql, (project_id,))
            messages = cursor.fetchall()
            for m in messages:
                if 'created_at' in m and m['created_at']:
                    m['created_at'] = m['created_at'].isoformat()
            return jsonify({'messages': messages}), 200
    except Exception as e:
        print('Get Messages Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/messages', methods=['POST'])
def post_message():
    data = request.get_json()
    sender_id = data.get('sender_id')
    project_id = data.get('project_id')
    text = data.get('text')

    if not sender_id or not project_id or not text:
        return jsonify({'error': 'Missing fields'}), 400

    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = 'INSERT INTO messages (sender_id, project_id, text) VALUES (%s, %s, %s)'
            cursor.execute(sql, (sender_id, project_id, text))
            connection.commit()
            
            msg_id = cursor.lastrowid
            sql_fetch = '''
                SELECT m.id, m.text, m.created_at, m.sender_id, u.first_name, u.role
                FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE m.id = %s
            '''
            cursor.execute(sql_fetch, (msg_id,))
            new_msg = cursor.fetchone()
            if new_msg and 'created_at' in new_msg and new_msg['created_at']:
                new_msg['created_at'] = new_msg['created_at'].isoformat()
            
            return jsonify({'message': 'Message sent', 'data': new_msg}), 201
    except Exception as e:
        print('Post Message Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/messages/read', methods=['PUT'])
def mark_messages_read():
    data = request.get_json()
    user_id = data.get('user_id')
    project_id = data.get('project_id')
    
    if not user_id or not project_id:
        return jsonify({'error': 'Missing fields'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = 'UPDATE messages SET is_read = TRUE WHERE project_id = %s AND sender_id != %s'
            cursor.execute(sql, (project_id, user_id))
            connection.commit()
            return jsonify({'success': True}), 200
    except Exception as e:
        print('Mark Read Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/messages/unread', methods=['GET'])
def get_unread_messages():
    user_id = request.args.get('user_id')
    role = request.args.get('role')
    
    if not user_id or not role:
        return jsonify({'error': 'Missing user_id or role'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            if role == 'admin':
                sql = '''
                    SELECT COUNT(*) as count 
                    FROM messages m 
                    JOIN projects p ON m.project_id = p.id 
                    WHERE p.designer_id = %s AND m.sender_id != %s AND m.is_read = FALSE
                '''
            else:
                sql = '''
                    SELECT COUNT(*) as count 
                    FROM messages m 
                    JOIN projects p ON m.project_id = p.id 
                    WHERE p.client_id = %s AND m.sender_id != %s AND m.is_read = FALSE
                '''
            cursor.execute(sql, (user_id, user_id))
            count = cursor.fetchone()['count']
            return jsonify({'unread': count}), 200
    except Exception as e:
        print('Get Unread Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/my_designer', methods=['GET'])
def get_my_designer():
    exclude_id = request.args.get('exclude_id')
    client_id = request.args.get('client_id')
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            designer = None
            if client_id:
                # 1. Try to find from projects
                sql_proj = "SELECT designer_id FROM projects WHERE client_id = %s LIMIT 1"
                cursor.execute(sql_proj, (client_id,))
                proj = cursor.fetchone()
                designer_id = None
                if proj:
                    designer_id = proj['designer_id']
                else:
                    # 2. Fall back to inquiries
                    sql_inq = "SELECT designer_id FROM inquiries WHERE client_id = %s LIMIT 1"
                    cursor.execute(sql_inq, (client_id,))
                    inq = cursor.fetchone()
                    if inq:
                        designer_id = inq['designer_id']
                
                if designer_id:
                    sql_des = "SELECT id, first_name, last_name, email, role FROM users WHERE id = %s AND role = 'admin'"
                    cursor.execute(sql_des, (designer_id,))
                    designer = cursor.fetchone()

            if not designer:
                if exclude_id:
                    sql = '''
                        SELECT id, first_name, last_name, email, role
                        FROM users 
                        WHERE role = 'admin' AND id != %s
                        ORDER BY id DESC LIMIT 1
                    '''
                    cursor.execute(sql, (exclude_id,))
                else:
                    sql = '''
                        SELECT id, first_name, last_name, email, role
                        FROM users 
                        WHERE role = 'admin' 
                        ORDER BY id DESC LIMIT 1
                    '''
                    cursor.execute(sql)
                designer = cursor.fetchone()
                
            if designer:
                return jsonify({'designer': designer}), 200
            else:
                return jsonify({'error': 'No designer found.'}), 404
    except Exception as e:
        print('Get Designer Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects', methods=['GET'])
def get_projects():
    user_id = request.args.get('user_id')
    role = request.args.get('role')
    
    if not user_id or not role:
        return jsonify({'error': 'Missing user_id or role'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            if role == 'admin':
                sql = '''
                    SELECT p.*, u.first_name as client_name, u.last_name as client_last_name
                    FROM projects p
                    JOIN users u ON p.client_id = u.id
                    WHERE p.designer_id = %s
                '''
            else:
                sql = '''
                    SELECT p.*, u.first_name as designer_name, u.last_name as designer_last_name
                    FROM projects p
                    JOIN users u ON p.designer_id = u.id
                    WHERE p.client_id = %s
                '''
            cursor.execute(sql, (user_id,))
            projects = cursor.fetchall()
            return jsonify({'projects': projects}), 200
    except Exception as e:
        print('Get Projects Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/progress', methods=['PUT'])
def update_project_progress(project_id):
    data = request.get_json()
    new_progress = data.get('progress')
    
    if new_progress is None:
        return jsonify({'error': 'Missing progress value'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = 'UPDATE projects SET progress = %s WHERE id = %s'
            cursor.execute(sql, (new_progress, project_id))
            connection.commit()
            return jsonify({'message': 'Progress updated successfully'}), 200
    except Exception as e:
        print('Update Progress Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/extra-payment', methods=['PUT'])
def toggle_extra_payment(project_id):
    try:
        data = request.get_json()
        request_extra = data.get('request_extra_payment', 0)
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute('UPDATE projects SET request_extra_payment = %s WHERE id = %s', (request_extra, project_id))
            connection.commit()
            return jsonify({'message': 'Extra payment request updated'}), 200
    except Exception as e:
        print('Update Extra Payment Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()


@app.route('/api/projects/<project_id>/layout', methods=['POST'])
def update_project_layout(project_id):
    dimensions = request.form.get('dimensions')
    file = request.files.get('layout_image')
    
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Handle image upload
            image_path = None
            if file and file.filename != '':
                filename = secure_filename(f"{project_id}_layout_{file.filename}")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                image_path = f"/static/uploads/{filename}"
                
            # Update query
            if image_path:
                sql = 'UPDATE projects SET layout_image_path = %s, layout_dimensions = %s, layout_status = "Pending Review" WHERE id = %s'
                cursor.execute(sql, (image_path, dimensions, project_id))
            else:
                sql = 'UPDATE projects SET layout_dimensions = %s, layout_status = "Pending Review" WHERE id = %s'
                cursor.execute(sql, (dimensions, project_id))
                
            connection.commit()
            return jsonify({'message': 'Layout updated successfully', 'image_path': image_path}), 200
    except Exception as e:
        print('Update Layout Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/layout/status', methods=['PUT'])
def update_project_layout_status(project_id):
    data = request.get_json()
    status = data.get('status')
    
    if not status:
        return jsonify({'error': 'Missing status'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = 'UPDATE projects SET layout_status = %s WHERE id = %s'
            cursor.execute(sql, (status, project_id))
            connection.commit()
            return jsonify({'message': 'Layout status updated successfully'}), 200
    except Exception as e:
        print('Update Layout Status Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

import urllib.request
from urllib.parse import quote

@app.route('/api/projects/<project_id>/generate-layout', methods=['POST'])
def generate_project_layout(project_id):
    try:
        data = request.get_json() or {}
        notes = data.get('notes', '').strip()
        
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Get project details for prompt
            cursor.execute("SELECT name, location FROM projects WHERE id = %s", (project_id,))
            proj = cursor.fetchone()
            if not proj:
                return jsonify({'error': 'Project not found'}), 404
            
            # Construct AI prompt
            base_prompt = f"2D architectural floor plan blueprint layout map for {proj['name']}."
            if notes:
                base_prompt += f" Must include specific dimensions and layout instructions: {notes}."
            else:
                base_prompt += " Minimalist, top-down view, clean black and white lines, professional architectural drawing."
                
            encoded_prompt = quote(base_prompt)
            image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=600&nologo=true"
            
            # Download image with proper headers
            filename = f"{project_id}_ai_layout_{uuid.uuid4().hex[:6]}.jpg"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            req = urllib.request.Request(
                image_url, 
                data=None, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            )
            with urllib.request.urlopen(req) as response, open(filepath, 'wb') as out_file:
                out_file.write(response.read())
            
            image_path = f"/static/uploads/{filename}"
            dimensions = "AI Generated Dimensions: Based on standard proportions for " + proj['name']
            
            # Update database
            sql = 'UPDATE projects SET layout_image_path = %s, layout_dimensions = %s, layout_status = "Pending Review" WHERE id = %s'
            cursor.execute(sql, (image_path, dimensions, project_id))
            connection.commit()
            
            return jsonify({'message': 'AI Layout generated successfully', 'image_path': image_path}), 200
    except Exception as e:
        print('AI Generation Error:', e)
        return jsonify({'error': 'Failed to generate layout.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/payments', methods=['POST'])
def record_payment():
    data = request.get_json()
    project_id = data.get('project_id')
    amount = data.get('amount')
    notes = data.get('notes', '')

    if not project_id or not amount:
        return jsonify({'error': 'Missing project_id or amount'}), 400

    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Insert into payments
            sql_insert = 'INSERT INTO payments (project_id, amount, notes, payment_method) VALUES (%s, %s, %s, %s)'
            cursor.execute(sql_insert, (project_id, amount, notes, data.get('payment_method', 'Other')))
            
            # Update project amount_paid
            sql_update = 'UPDATE projects SET amount_paid = amount_paid + %s WHERE id = %s'
            cursor.execute(sql_update, (amount, project_id))
            
            connection.commit()
            return jsonify({'success': True, 'message': 'Payment recorded successfully'}), 201
    except Exception as e:
        print('Record Payment Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/payments', methods=['GET'])
def get_project_payments(project_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = 'SELECT * FROM payments WHERE project_id = %s ORDER BY created_at DESC'
            cursor.execute(sql, (project_id,))
            payments = cursor.fetchall()
            for pay in payments:
                if 'created_at' in pay and pay['created_at']:
                    pay['created_at'] = pay['created_at'].isoformat()
            return jsonify({'payments': payments}), 200
    except Exception as e:
        print('Get Project Payments Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/reports', methods=['GET'])
def get_reports():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'Missing user_id'}), 400

    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Get user role
            cursor.execute("SELECT role FROM users WHERE id = %s", (user_id,))
            user_data = cursor.fetchone()
            role = user_data['role'] if user_data else 'user'
            
            # Get project financials
            if role == 'admin':
                sql_projects = '''
                    SELECT p.id, p.name, p.budget, p.amount_paid, u.first_name as client_name
                    FROM projects p
                    JOIN users u ON p.client_id = u.id
                    WHERE p.designer_id = %s
                '''
            else:
                sql_projects = '''
                    SELECT p.id, p.name, p.budget, p.amount_paid, u.first_name as client_name
                    FROM projects p
                    JOIN users u ON p.client_id = u.id
                    WHERE p.client_id = %s
                '''
            cursor.execute(sql_projects, (user_id,))
            projects = cursor.fetchall()
            
            # Format projects and calculate totals
            total_budget = 0
            total_revenue = 0
            pending_balances = 0
            for p in projects:
                budget = float(p['budget'] or 0)
                paid = float(p['amount_paid'] or 0)
                total_budget += budget
                total_revenue += paid
                pending_balances += max(0, budget - paid)
                p['budget'] = budget
                p['amount_paid'] = paid
                p['pending'] = max(0, budget - paid)

            # Get recent payments
            if role == 'admin':
                sql_payments = '''
                    SELECT pay.id, pay.amount, pay.notes, pay.payment_method, pay.created_at, p.name as project_name
                    FROM payments pay
                    JOIN projects p ON pay.project_id = p.id
                    WHERE p.designer_id = %s
                    ORDER BY pay.created_at DESC LIMIT 20
                '''
            else:
                sql_payments = '''
                    SELECT pay.id, pay.amount, pay.notes, pay.payment_method, pay.created_at, p.name as project_name
                    FROM payments pay
                    JOIN projects p ON pay.project_id = p.id
                    WHERE p.client_id = %s
                    ORDER BY pay.created_at DESC LIMIT 20
                '''
            cursor.execute(sql_payments, (user_id,))
            payments = cursor.fetchall()
            for pay in payments:
                if 'created_at' in pay and pay['created_at']:
                    pay['created_at'] = pay['created_at'].isoformat()
                    
            return jsonify({
                'total_budget': total_budget,
                'total_revenue': total_revenue,
                'pending_balances': pending_balances,
                'projects': projects,
                'payments': payments
            }), 200
    except Exception as e:
        print('Get Reports Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/users/search', methods=['GET'])
def search_users():
    query = request.args.get('q', '').strip()
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            if query:
                sql = """
                    SELECT id, first_name, last_name, email, phone, role 
                    FROM users 
                    WHERE first_name LIKE %s OR last_name LIKE %s OR email LIKE %s 
                    LIMIT 15
                """
                cursor.execute(sql, (f'%{query}%', f'%{query}%', f'%{query}%'))
            else:
                sql = "SELECT id, first_name, last_name, email, phone, role FROM users LIMIT 15"
                cursor.execute(sql)
            users = cursor.fetchall()
            return jsonify({'users': users}), 200
    except Exception as e:
        print('Search Users Error:', e)
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

import csv
from io import StringIO
from flask import Response

@app.route('/api/reports/download', methods=['GET'])
def download_report():
    def safe_float(val):
        if not val:
            return 0.0
        if isinstance(val, (int, float)):
            return float(val)
        try:
            return float(str(val).replace('₹', '').replace(',', '').strip())
        except Exception:
            return 0.0

    user_id = request.args.get('user_id')
    report_type = request.args.get('type')
    
    if not user_id or not report_type:
        return jsonify({'error': 'Missing user_id or type'}), 400

    try:
        connection = get_db_connection()
        output = StringIO()
        writer = csv.writer(output)
        
        with connection.cursor() as cursor:
            if report_type == 'projects':
                writer.writerow(['Project ID', 'Name', 'Client Name', 'Location', 'Budget', 'Amount Paid', 'Progress', 'Status'])
                sql = '''
                    SELECT p.id, p.name, u.first_name, p.location, p.budget, p.amount_paid, p.progress, p.status 
                    FROM projects p JOIN users u ON p.client_id = u.id WHERE p.designer_id = %s
                '''
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    writer.writerow([row['id'], row['name'], row['first_name'], row['location'], row['budget'], row['amount_paid'], row['progress'], row['status']])
                    
            elif report_type == 'clients':
                writer.writerow(['Client ID', 'Name', 'Email', 'Phone', 'Total Projects', 'Total Spend'])
                sql = '''
                    SELECT u.id, u.first_name, u.last_name, u.email, u.phone, COUNT(p.id) as projects, SUM(p.budget) as total_spend
                    FROM users u JOIN projects p ON u.id = p.client_id WHERE p.designer_id = %s GROUP BY u.id
                '''
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    name = f"{row['first_name']} {row['last_name'] or ''}".strip()
                    writer.writerow([row['id'], name, row['email'], row['phone'], row['projects'], row['total_spend']])
                    
            elif report_type == 'financials':
                writer.writerow(['Payment ID', 'Project Name', 'Client Name', 'Amount', 'Method', 'Notes', 'Date'])
                sql = '''
                    SELECT pay.id, p.name as project_name, u.first_name as client_name, pay.amount, pay.payment_method, pay.notes, pay.created_at
                    FROM payments pay JOIN projects p ON pay.project_id = p.id JOIN users u ON p.client_id = u.id
                    WHERE p.designer_id = %s ORDER BY pay.created_at DESC
                '''
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    writer.writerow([row['id'], row['project_name'], row['client_name'], row['amount'], row['payment_method'], row['notes'], row['created_at']])
                    
            elif report_type == 'expenses':
                writer.writerow(['Expense ID', 'Project Name', 'Category', 'Description', 'Amount', 'Date'])
                sql = '''
                    SELECT e.id, p.name as project_name, e.category, e.description, e.amount, e.created_at
                    FROM project_expenses e JOIN projects p ON e.project_id = p.id
                    WHERE p.designer_id = %s ORDER BY e.created_at DESC
                '''
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    writer.writerow([row['id'], row['project_name'], row['category'], row['description'], row['amount'], row['created_at']])
                    
            elif report_type == 'inquiries':
                writer.writerow(['Inquiry ID', 'Client Name', 'Project Name', 'Type', 'Location', 'Budget', 'Status', 'Date'])
                sql = '''
                    SELECT i.id, u.first_name as client_name, i.name, i.type, i.location, i.budget, i.status, i.created_at
                    FROM inquiries i JOIN users u ON i.client_id = u.id
                    WHERE i.designer_id = %s ORDER BY i.created_at DESC
                '''
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    writer.writerow([row['id'], row['client_name'], row['name'], row['type'], row['location'], row['budget'], row['status'], row['created_at']])
                    
            elif report_type == 'milestones':
                writer.writerow(['Milestone ID', 'Project Name', 'Client', 'Title', 'Status', 'Date'])
                sql = '''
                    SELECT m.id, p.name as project_name, u.first_name as client_name, m.title, m.is_completed, m.created_at
                    FROM milestones m JOIN projects p ON m.project_id = p.id JOIN users u ON p.client_id = u.id
                    WHERE p.designer_id = %s ORDER BY m.created_at DESC
                '''
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    status_str = 'Completed' if row['is_completed'] == 1 else 'Pending'
                    writer.writerow([row['id'], row['project_name'], row['client_name'], row['title'], status_str, row['created_at']])
                    
            elif report_type == 'inventory':
                writer.writerow(['Item ID', 'Item Name', 'Category', 'Quantity', 'Unit', 'Unit Cost', 'Total Value'])
                sql = 'SELECT id, item_name, category, quantity, unit, unit_price FROM inventory WHERE designer_id = %s ORDER BY category, item_name'
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    total_value = float(row['quantity'] or 0) * float(row['unit_price'] or 0)
                    writer.writerow([row['id'], row['item_name'], row['category'], row['quantity'], row['unit'], row['unit_price'], total_value])
                    
            elif report_type == 'messages':
                writer.writerow(['Message ID', 'Project Name', 'Sender', 'Message Text', 'Read Status', 'Date'])
                sql = '''
                    SELECT m.id, p.name as project_name, u.first_name as sender_name, m.text, m.is_read, m.created_at
                    FROM messages m JOIN projects p ON m.project_id = p.id JOIN users u ON m.sender_id = u.id
                    WHERE p.designer_id = %s ORDER BY m.created_at DESC
                '''
                cursor.execute(sql, (user_id,))
                for row in cursor.fetchall():
                    writer.writerow([row['id'], row['project_name'], row['sender_name'], row['text'], row['is_read'], row['created_at']])
                    
            elif report_type == 'logins':
                # Simplified activity log from inquiries, projects, messages since no dedicated login log exists
                writer.writerow(['Activity Type', 'Details', 'Date'])
                # Inquiries
                cursor.execute("SELECT 'New Inquiry' as type, name as details, created_at FROM inquiries WHERE designer_id = %s", (user_id,))
                for row in cursor.fetchall(): writer.writerow([row['type'], row['details'], row['created_at']])
                # Projects
                cursor.execute("SELECT 'Project Created' as type, name as details, created_at FROM projects WHERE designer_id = %s", (user_id,))
                for row in cursor.fetchall(): writer.writerow([row['type'], row['details'], row['created_at']])
                
            elif report_type == 'monthly_summary':
                writer.writerow(['Monthly Report - Business Performance Summary'])
                writer.writerow(['Scope: Last 30 Days Activity'])
                writer.writerow([])
                writer.writerow(['--- RECENT 30 DAYS FINANCIAL LEDGER ---'])
                writer.writerow(['Payment ID', 'Project Name', 'Client Name', 'Amount', 'Method', 'Date'])
                sql_fin = '''
                    SELECT pay.id, p.name as project_name, u.first_name as client_name, pay.amount, pay.payment_method, pay.created_at
                    FROM payments pay JOIN projects p ON pay.project_id = p.id JOIN users u ON p.client_id = u.id
                    WHERE p.designer_id = %s AND pay.created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                    ORDER BY pay.created_at DESC
                '''
                cursor.execute(sql_fin, (user_id,))
                for row in cursor.fetchall():
                    dt = row['created_at'].strftime('%Y-%m-%d %H:%M') if row['created_at'] else ''
                    writer.writerow([row['id'], row['project_name'], row['client_name'], f"₹{safe_float(row['amount']):,.2f}", row['payment_method'], dt])
                
                writer.writerow([])
                writer.writerow(['--- COMPLETED MILESTONES (LAST 30 DAYS) ---'])
                writer.writerow(['Milestone ID', 'Project Name', 'Milestone Title', 'Date Completed'])
                sql_ms = '''
                    SELECT m.id, p.name as project_name, m.title, m.created_at
                    FROM milestones m JOIN projects p ON m.project_id = p.id
                    WHERE p.designer_id = %s AND m.is_completed = 1 AND m.created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                    ORDER BY m.created_at DESC
                '''
                cursor.execute(sql_ms, (user_id,))
                for row in cursor.fetchall():
                    dt = row['created_at'].strftime('%Y-%m-%d %H:%M') if row['created_at'] else ''
                    writer.writerow([row['id'], row['project_name'], row['title'], dt])
                    
            elif report_type == 'weekly_activity':
                writer.writerow(['Weekly Activity Ledger - Recent Studio Actions'])
                writer.writerow(['Scope: Last 7 Days Activity'])
                writer.writerow([])
                writer.writerow(['--- NEW LEADS & INQUIRIES (LAST 7 DAYS) ---'])
                writer.writerow(['Inquiry ID', 'Client Name', 'Project Scope', 'Budget', 'Date Received'])
                sql_inq = '''
                    SELECT i.id, u.first_name as client_name, i.name, i.budget, i.created_at
                    FROM inquiries i JOIN users u ON i.client_id = u.id
                    WHERE i.designer_id = %s AND i.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                    ORDER BY i.created_at DESC
                '''
                cursor.execute(sql_inq, (user_id,))
                for row in cursor.fetchall():
                    dt = row['created_at'].strftime('%Y-%m-%d %H:%M') if row['created_at'] else ''
                    writer.writerow([row['id'], row['client_name'], row['name'], f"₹{safe_float(row['budget']):,.2f}", dt])
                
                writer.writerow([])
                writer.writerow(['--- NEW CHAT MESSAGES (LAST 7 DAYS) ---'])
                writer.writerow(['Message ID', 'Project Name', 'Sender', 'Text Content', 'Timestamp'])
                sql_msg = '''
                    SELECT m.id, p.name as project_name, u.first_name as sender_name, m.text, m.created_at
                    FROM messages m JOIN projects p ON m.project_id = p.id JOIN users u ON m.sender_id = u.id
                    WHERE p.designer_id = %s AND m.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                    ORDER BY m.created_at DESC
                '''
                cursor.execute(sql_msg, (user_id,))
                for row in cursor.fetchall():
                    dt = row['created_at'].strftime('%Y-%m-%d %H:%M') if row['created_at'] else ''
                    writer.writerow([row['id'], row['project_name'], row['sender_name'], row['text'], dt])

            elif report_type == 'client_summary':
                client_id = request.args.get('client_id')
                if not client_id:
                    cursor.execute('''
                        SELECT u.id, u.first_name, u.last_name FROM users u 
                        JOIN projects p ON u.id = p.client_id WHERE p.designer_id = %s LIMIT 1
                    ''', (user_id,))
                    first_c = cursor.fetchone()
                    if first_c:
                        client_id = first_c['id']
                
                if not client_id:
                    writer.writerow(['Individual Client Summary - No Active Clients Found'])
                else:
                    cursor.execute("SELECT first_name, last_name, email, phone FROM users WHERE id = %s", (client_id,))
                    c_info = cursor.fetchone()
                    c_name = f"{c_info['first_name']} {c_info['last_name'] or ''}".strip() if c_info else "Client"
                    
                    writer.writerow([f"Individual Client Portfolio Ledger - {c_name.upper()}"])
                    if c_info:
                        writer.writerow([f"Email: {c_info['email']} | Phone: {c_info['phone']}"])
                    writer.writerow([])
                    
                    writer.writerow(['--- ACTIVE PROJECTS ---'])
                    writer.writerow(['Project ID', 'Project Name', 'Location', 'Budget', 'Amount Paid', 'Progress', 'Status'])
                    sql_p = '''
                        SELECT id, name, location, budget, amount_paid, progress, status 
                        FROM projects WHERE client_id = %s AND designer_id = %s
                    '''
                    cursor.execute(sql_p, (client_id, user_id))
                    for row in cursor.fetchall():
                        writer.writerow([row['id'], row['name'], row['location'], f"₹{safe_float(row['budget']):,.2f}", f"₹{safe_float(row['amount_paid']):,.2f}", f"{row['progress']}%", row['status']])
                    
                    writer.writerow([])
                    writer.writerow(['--- PROJECT PAYMENTS & LEDGER ---'])
                    writer.writerow(['Payment ID', 'Project Name', 'Amount', 'Method', 'Date'])
                    sql_pay = '''
                        SELECT pay.id, p.name as project_name, pay.amount, pay.payment_method, pay.created_at
                        FROM payments pay JOIN projects p ON pay.project_id = p.id
                        WHERE p.client_id = %s AND p.designer_id = %s ORDER BY pay.created_at DESC
                    '''
                    cursor.execute(sql_pay, (client_id, user_id))
                    for row in cursor.fetchall():
                        dt = row['created_at'].strftime('%Y-%m-%d %H:%M') if row['created_at'] else ''
                        writer.writerow([row['id'], row['project_name'], f"₹{safe_float(row['amount']):,.2f}", row['payment_method'], dt])
                
            elif report_type == 'all':
                cursor.execute("SHOW TABLES")
                db_name = db_config['database']
                tables = [row[f'Tables_in_{db_name}'] for row in cursor.fetchall()]
                for table in tables:
                    writer.writerow([f'--- TABLE: {table.upper()} ---'])
                    cursor.execute(f"SELECT * FROM {table}")
                    rows = cursor.fetchall()
                    if rows:
                        headers = list(rows[0].keys())
                        writer.writerow(headers)
                        for r in rows:
                            writer.writerow([r[h] for h in headers])
                    else:
                        writer.writerow(['(Empty)'])
                    writer.writerow([])
                    
            else:
                return jsonify({'error': 'Invalid report type'}), 400

        output.seek(0)
        return Response(
            output, 
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment;filename={report_type}_report.csv"}
        )
    except Exception as e:
        print('Download Report Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    user_id = request.args.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'Missing user_id'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Total Clients
            cursor.execute('SELECT COUNT(DISTINCT client_id) as count FROM projects WHERE designer_id = %s', (user_id,))
            total_clients = cursor.fetchone()['count']
            
            # Active Projects
            cursor.execute("SELECT COUNT(*) as count FROM projects WHERE designer_id = %s AND status = 'In Progress'", (user_id,))
            active_projects = cursor.fetchone()['count']
            
            # Pending Approvals (from inquiries table)
            cursor.execute("SELECT COUNT(*) as count FROM inquiries WHERE designer_id = %s AND status = 'Pending'", (user_id,))
            pending_approvals = cursor.fetchone()['count']
            
            # Revenue
            cursor.execute("SELECT SUM(budget) as total FROM projects WHERE designer_id = %s", (user_id,))
            res = cursor.fetchone()
            revenue = res['total'] if res and res['total'] else 0
            
            # Format revenue
            if revenue >= 100000:
                rev_str = f"₹{revenue/100000:.1f}L"
            else:
                rev_str = f"₹{revenue:,.0f}"
                
            stats = {
                'total_clients': total_clients,
                'active_projects': active_projects,
                'pending_approvals': pending_approvals,
                'revenue': rev_str
            }
            return jsonify({'stats': stats}), 200
    except Exception as e:
        print('Get Stats Error:', e)
        return jsonify({'error': 'Internal server error.'}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()


import uuid

@app.route('/api/inquiries', methods=['POST'])
def create_inquiry():
    inq_id = str(uuid.uuid4())[:8]
    
    # Check if multipart/form-data or JSON
    if request.content_type and 'multipart/form-data' in request.content_type:
        client_id = request.form.get('client_id')
        designer_id = request.form.get('designer_id')
        name = request.form.get('name')
        inq_type = request.form.get('type')
        location = request.form.get('location')
        budget = request.form.get('budget')
        timeline = request.form.get('timeline')
        vision = request.form.get('vision')
        
        # Save multiple uploaded images
        uploaded_files = request.files.getlist('images')
        saved_paths = []
        for file in uploaded_files:
            if file and file.filename != '':
                orig_filename = secure_filename(file.filename)
                unique_filename = str(uuid.uuid4())[:8] + "_" + orig_filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(filepath)
                saved_paths.append('static/uploads/' + unique_filename)
        
        import json
        images_json = json.dumps(saved_paths) if saved_paths else None
    else:
        data = request.get_json()
        client_id = data.get('client_id')
        designer_id = data.get('designer_id')
        name = data.get('name')
        inq_type = data.get('type')
        location = data.get('location')
        budget = data.get('budget')
        timeline = data.get('timeline')
        vision = data.get('vision')
        images_json = None
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = '''
                INSERT INTO inquiries 
                (id, client_id, designer_id, name, type, location, budget, timeline, vision, images)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            '''
            cursor.execute(sql, (
                inq_id, client_id, designer_id, 
                name, inq_type, location, 
                budget, timeline, vision, images_json
            ))
            connection.commit()
            return jsonify({'success': True, 'id': inq_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/inquiries', methods=['GET'])
def get_inquiries():
    user_id = request.args.get('user_id')
    
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Show only inquiries assigned to this specific designer
            sql = '''
                SELECT i.*, u.first_name as client_name, u.last_name as client_last_name
                FROM inquiries i
                JOIN users u ON i.client_id = u.id
                WHERE i.status = 'Pending' AND i.designer_id = %s
                ORDER BY i.created_at DESC
            '''
            cursor.execute(sql, (user_id,))
            inquiries = cursor.fetchall()
            return jsonify({'inquiries': inquiries}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/inquiries/<id>/approve', methods=['PUT'])
def approve_inquiry(id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Get inquiry
            cursor.execute('SELECT * FROM inquiries WHERE id = %s', (id,))
            inq = cursor.fetchone()
            if not inq: return jsonify({'error': 'Not found'}), 404
            
            # Update status
            cursor.execute('UPDATE inquiries SET status = "Approved" WHERE id = %s', (id,))
            
            # Create project
            proj_id = 'p' + str(uuid.uuid4())[:6]
            sql = '''
                INSERT INTO projects (id, client_id, designer_id, name, location, budget, progress, status)
                VALUES (%s, %s, %s, %s, %s, %s, 0, 'In Progress')
            '''
            # parse budget to float if possible, else 0
            try:
                budget_clean = inq['budget'].replace(',', '').replace('₹', '')
                budget_num = float(budget_clean)
            except:
                budget_num = 0
                
            cursor.execute(sql, (proj_id, inq['client_id'], inq['designer_id'], inq['name'], inq['location'], budget_num))
            
            # Create default milestones
            default_milestones = [
                "Initial Consultation",
                "Concept & Layout",
                "Material Selection",
                "Procurement",
                "Execution"
            ]
            for m_title in default_milestones:
                cursor.execute("INSERT INTO milestones (project_id, title) VALUES (%s, %s)", (proj_id, m_title))
                
            # Clone inquiry photos to the new project files workspace
            if inq.get('images'):
                import json
                try:
                    img_list = json.loads(inq['images'])
                    for filepath in img_list:
                        filename = filepath.split('/')[-1]
                        # Remove uuid prefix if displaying a clean filename
                        clean_filename = filename.split('_', 1)[-1] if '_' in filename else filename
                        cursor.execute(
                            "INSERT INTO files (project_id, uploader_id, filename, filepath) VALUES (%s, %s, %s, %s)",
                            (proj_id, inq['client_id'], clean_filename, filepath)
                        )
                except Exception as ex:
                    print("Error cloning inquiry images:", ex)
                
            connection.commit()
            return jsonify({'success': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/inquiries/<id>/decline', methods=['PUT'])
def decline_inquiry(id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute('UPDATE inquiries SET status = "Declined" WHERE id = %s', (id,))
            connection.commit()
            return jsonify({'success': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/inquiries/<id>', methods=['DELETE'])
def delete_inquiry(id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute('DELETE FROM inquiries WHERE id = %s', (id,))
            connection.commit()
            return jsonify({'success': True, 'message': 'Inquiry deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/milestones', methods=['GET'])
def get_milestones(project_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute('SELECT * FROM milestones WHERE project_id = %s ORDER BY id ASC', (project_id,))
            milestones = cursor.fetchall()
            return jsonify({'milestones': milestones}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/milestones', methods=['POST'])
def add_milestone(project_id):
    data = request.get_json()
    title = data.get('title')
    if not title:
        return jsonify({'error': 'Title is required'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO milestones (project_id, title) VALUES (%s, %s)", (project_id, title))
            connection.commit()
            
            # Recalculate progress
            cursor.execute("SELECT COUNT(*) as total, SUM(CASE WHEN is_completed = TRUE THEN 1 ELSE 0 END) as completed FROM milestones WHERE project_id = %s", (project_id,))
            res = cursor.fetchone()
            total = res['total']
            completed = res['completed'] or 0
            new_progress = int((completed / total) * 100) if total > 0 else 0
            cursor.execute("UPDATE projects SET progress = %s WHERE id = %s", (new_progress, project_id))
            connection.commit()
            
            return jsonify({'success': True}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/milestones/<id>', methods=['PUT'])
def update_milestone(id):
    data = request.get_json()
    is_completed = data.get('is_completed')
    
    if is_completed is None:
        return jsonify({'error': 'is_completed is required'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Get project_id for this milestone
            cursor.execute("SELECT project_id FROM milestones WHERE id = %s", (id,))
            ms = cursor.fetchone()
            if not ms:
                return jsonify({'error': 'Not found'}), 404
            project_id = ms['project_id']
            
            # Update milestone
            cursor.execute("UPDATE milestones SET is_completed = %s WHERE id = %s", (is_completed, id))
            connection.commit()
            
            # Recalculate progress
            cursor.execute("SELECT COUNT(*) as total, SUM(CASE WHEN is_completed = TRUE THEN 1 ELSE 0 END) as completed FROM milestones WHERE project_id = %s", (project_id,))
            res = cursor.fetchone()
            total = res['total']
            completed = res['completed'] or 0
            new_progress = int((completed / total) * 100) if total > 0 else 0
            
            cursor.execute("UPDATE projects SET progress = %s WHERE id = %s", (new_progress, project_id))
            connection.commit()
            
            return jsonify({'success': True, 'progress': new_progress}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/activity', methods=['GET'])
def get_activity():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'Missing user_id'}), 400

    try:
        connection = get_db_connection()
        activities = []
        with connection.cursor() as cursor:
            # 1. Recent Messages (from clients to this designer)
            sql_msg = '''
                SELECT 'message' as type, m.text as title, m.created_at, u.first_name as user_name, p.name as project_name
                FROM messages m
                JOIN users u ON m.sender_id = u.id
                JOIN projects p ON m.project_id = p.id
                WHERE p.designer_id = %s AND u.role = 'user'
                ORDER BY m.created_at DESC LIMIT 5
            '''
            cursor.execute(sql_msg, (user_id,))
            for r in cursor.fetchall():
                activities.append({
                    'type': 'message',
                    'text': f"{r['user_name']} replied on {r['project_name']}",
                    'time': r['created_at'].isoformat(),
                    'icon': '💬'
                })

            # 2. Recent Inquiries
            sql_inq = '''
                SELECT 'inquiry' as type, i.id, i.name, i.created_at, u.first_name as user_name
                FROM inquiries i
                JOIN users u ON i.client_id = u.id
                WHERE i.designer_id = %s
                ORDER BY i.created_at DESC LIMIT 5
            '''
            cursor.execute(sql_inq, (user_id,))
            for r in cursor.fetchall():
                activities.append({
                    'type': 'inquiry',
                    'id': r['id'],
                    'text': f"New inquiry: {r['name']} from {r['user_name']}",
                    'time': r['created_at'].isoformat(),
                    'icon': '📋'
                })

            # 3. Recent Project Approvals (Newly created projects)
            sql_proj = '''
                SELECT 'project' as type, p.name, p.created_at, u.first_name as user_name
                FROM projects p
                JOIN users u ON p.client_id = u.id
                WHERE p.designer_id = %s
                ORDER BY p.created_at DESC LIMIT 5
            '''
            cursor.execute(sql_proj, (user_id,))
            for r in cursor.fetchall():
                activities.append({
                    'type': 'project',
                    'text': f"Approved: {r['name']} project",
                    'time': r['created_at'].isoformat(),
                    'icon': '✦'
                })

        # Sort all by time
        activities.sort(key=lambda x: x['time'], reverse=True)
        return jsonify({'activities': activities[:10]}), 200

    except Exception as e:
        print('Get Activity Error:', e)
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/files', methods=['GET'])
def get_files(project_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute('SELECT * FROM files WHERE project_id = %s ORDER BY created_at DESC', (project_id,))
            files = cursor.fetchall()
            for f in files:
                if 'created_at' in f and f['created_at']:
                    f['created_at'] = f['created_at'].isoformat()
            return jsonify({'files': files}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/files', methods=['POST'])
def upload_file(project_id):
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    uploader_id = request.form.get('uploader_id')
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if not uploader_id:
        return jsonify({'error': 'uploader_id required'}), 400

    if file:
        original_filename = secure_filename(file.filename)
        # Create a unique filename
        unique_filename = str(uuid.uuid4()) + "_" + original_filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Save to database (save relative path)
        db_filepath = 'static/uploads/' + unique_filename
        
        try:
            connection = get_db_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO files (project_id, uploader_id, filename, filepath) VALUES (%s, %s, %s, %s)",
                    (project_id, uploader_id, original_filename, db_filepath)
                )
                connection.commit()
                return jsonify({'success': True, 'filepath': db_filepath}), 201
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            if 'connection' in locals() and connection.open:
                connection.close()

# Serve frontend pages (MUST be after all /api routes)
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'designdesk_app')

@app.route('/')
def serve_home():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/static/uploads/<path:filename>')
def serve_uploads(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/<path:filename>')
def serve_frontend(filename):
    try:
        return send_from_directory(FRONTEND_DIR, filename)
    except:
        return 'Not found', 404

@app.route('/static/avatars/<path:filename>')
def serve_avatars(filename):
    return send_from_directory(app.config['AVATAR_FOLDER'], filename)

@app.route('/api/users/<user_id>/avatar', methods=['POST'])
def upload_avatar(user_id):
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file:
        original_filename = secure_filename(file.filename)
        unique_filename = str(uuid.uuid4()) + "_" + original_filename
        filepath = os.path.join(app.config['AVATAR_FOLDER'], unique_filename)
        file.save(filepath)
        
        db_filepath = 'static/avatars/' + unique_filename
        
        try:
            connection = get_db_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE users SET avatar_path = %s WHERE id = %s",
                    (db_filepath, user_id)
                )
                connection.commit()
                return jsonify({'success': True, 'avatar_path': db_filepath}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            if 'connection' in locals() and connection.open:
                connection.close()

@app.route('/api/inventory/<designer_id>', methods=['GET'])
def get_inventory(designer_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT i.*, p.name as project_name 
                FROM inventory i 
                LEFT JOIN projects p ON i.project_id = p.id 
                WHERE i.designer_id = %s 
                ORDER BY i.created_at DESC
            """, (designer_id,))
            items = cursor.fetchall()
            return jsonify({'inventory': items}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/inventory', methods=['POST'])
def add_inventory():
    data = request.get_json()
    designer_id = data.get('designer_id')
    item_name = data.get('item_name')
    category = data.get('category', 'Material')
    quantity = data.get('quantity', 0)
    unit = data.get('unit', 'units')
    project_id = data.get('project_id')
    unit_price = data.get('unit_price', 0.00)
    
    if not designer_id or not item_name:
        return jsonify({'error': 'designer_id and item_name are required'}), 400
        
    status = 'Out of Stock' if int(quantity) == 0 else ('Low Stock' if int(quantity) < 10 else 'In Stock')
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO inventory (designer_id, item_name, category, quantity, unit, status, project_id, unit_price) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (designer_id, item_name, category, quantity, unit, status, project_id, unit_price)
            )
            item_id = cursor.lastrowid
            
            # Sync with project expenses if linked
            if project_id:
                amount = float(quantity) * float(unit_price)
                description = f"{item_name} ({quantity} {unit} @ ₹{float(unit_price):,.2f}/unit)"
                cursor.execute(
                    "INSERT INTO project_expenses (project_id, category, description, amount, inventory_item_id) VALUES (%s, %s, %s, %s, %s)",
                    (project_id, 'Material', description, amount, item_id)
                )
                
            connection.commit()
            return jsonify({'success': True, 'id': item_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/inventory/<item_id>', methods=['DELETE'])
def delete_inventory(item_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM inventory WHERE id = %s", (item_id,))
            connection.commit()
            return jsonify({'success': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/inventory/<item_id>', methods=['PUT'])
def update_inventory(item_id):
    try:
        data = request.get_json()
        quantity = data.get('quantity')
        unit_price = data.get('unit_price')
        
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Load item
            cursor.execute("SELECT * FROM inventory WHERE id = %s", (item_id,))
            item = cursor.fetchone()
            if not item:
                return jsonify({'error': 'Item not found'}), 404
            
            # Use current values if not provided
            new_qty = int(quantity) if quantity is not None else int(item['quantity'] or 0)
            new_price = float(unit_price) if unit_price is not None else float(item['unit_price'] or 0)
            
            status = 'Out of Stock' if new_qty == 0 else ('Low Stock' if new_qty < 10 else 'In Stock')
            
            cursor.execute(
                "UPDATE inventory SET quantity = %s, status = %s, unit_price = %s WHERE id = %s",
                (new_qty, status, new_price, item_id)
            )
            
            # Sync with project expenses if linked
            if item['project_id']:
                amount = float(new_qty) * float(new_price)
                description = f"{item['item_name']} ({new_qty} {item['unit']} @ ₹{float(new_price):,.2f}/unit)"
                cursor.execute("SELECT id FROM project_expenses WHERE inventory_item_id = %s", (item_id,))
                expense_row = cursor.fetchone()
                if expense_row:
                    cursor.execute(
                        "UPDATE project_expenses SET amount = %s, description = %s WHERE inventory_item_id = %s",
                        (amount, description, item_id)
                    )
                else:
                    cursor.execute(
                        "INSERT INTO project_expenses (project_id, category, description, amount, inventory_item_id) VALUES (%s, %s, %s, %s, %s)",
                        (item['project_id'], 'Material', description, amount, item_id)
                    )
            
            connection.commit()
            return jsonify({'success': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/expenses', methods=['GET'])
def get_project_expenses(project_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Get total budget from projects table
            cursor.execute("SELECT budget, amount_paid FROM projects WHERE id = %s", (project_id,))
            project = cursor.fetchone()
            if not project:
                return jsonify({'error': 'Project not found'}), 404
                
            budget = float(project['budget'] or 0)
            
            # Get expenses
            cursor.execute("SELECT * FROM project_expenses WHERE project_id = %s ORDER BY created_at DESC", (project_id,))
            expenses = cursor.fetchall()
            
            # Calculate totals
            total_spent = 0
            category_totals = {'Material': 0, 'Labor': 0, 'Installation': 0, 'Other': 0}
            
            for exp in expenses:
                amount = float(exp['amount'])
                total_spent += amount
                cat = exp['category']
                if cat in category_totals:
                    category_totals[cat] += amount
                else:
                    category_totals['Other'] += amount
                
                if 'created_at' in exp and exp['created_at']:
                    exp['created_at'] = exp['created_at'].isoformat()
            
            return jsonify({
                'budget': budget,
                'total_spent': total_spent,
                'remaining': max(0, budget - total_spent),
                'category_totals': category_totals,
                'expenses': expenses
            }), 200
    except Exception as e:
        print('Get Expenses Error:', e)
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/projects/<project_id>/expenses', methods=['POST'])
def add_project_expense(project_id):
    data = request.get_json()
    category = data.get('category', 'Material')
    description = data.get('description')
    amount = data.get('amount')
    
    if not description or not amount:
        return jsonify({'error': 'Description and amount are required'}), 400
        
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO project_expenses (project_id, category, description, amount) VALUES (%s, %s, %s, %s)",
                (project_id, category, description, amount)
            )
            connection.commit()
            return jsonify({'success': True, 'id': cursor.lastrowid}), 201
    except Exception as e:
        print('Add Expense Error:', e)
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/expenses/<expense_id>', methods=['DELETE'])
def delete_project_expense(expense_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM project_expenses WHERE id = %s", (expense_id,))
            connection.commit()
            return jsonify({'success': True}), 200
    except Exception as e:
        print('Delete Expense Error:', e)
        return jsonify({'error': str(e)}), 500
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()

@app.route('/api/notify', methods=['POST'])
def send_notification():
    data = request.get_json()
    email = data.get('email')
    subject = data.get('subject')
    message = data.get('message')

    if not email or not subject or not message:
        return jsonify({'error': 'Missing fields'}), 400

    print(f"\n==================================================")
    print(f" MOCK EMAIL SENT ")
    print(f"==================================================")
    print(f"To: {email}")
    print(f"Subject: {subject}")
    print(f"--------------------------------------------------")
    print(f"{message}")
    print(f"==================================================\n")
    
    return jsonify({'success': True, 'message': 'Email notification triggered successfully.'}), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3000))
    print(f'Flask Backend server is running at http://localhost:{port}')
    app.run(host='0.0.0.0', port=port, debug=True)
