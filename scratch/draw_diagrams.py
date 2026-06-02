import os
from PIL import Image, ImageDraw, ImageFont

# Set up output directory
os.makedirs("scratch/diagrams", exist_ok=True)

# Try loading standard Windows Arial fonts for pixel-perfect crispness
try:
    font_title = ImageFont.truetype("arial.ttf", 20)
    font_subtitle = ImageFont.truetype("arial.ttf", 14)
    font_bold = ImageFont.truetype("arial.ttf", 11)
    font_regular = ImageFont.truetype("arial.ttf", 10)
    font_small = ImageFont.truetype("arial.ttf", 8.5)
except IOError:
    # Fallback to default
    font_title = ImageFont.load_default()
    font_subtitle = ImageFont.load_default()
    font_bold = ImageFont.load_default()
    font_regular = ImageFont.load_default()
    font_small = ImageFont.load_default()

def draw_box(draw, x1, y1, x2, y2, title, fields=[], bg_color=(255, 255, 255), border_color=(0, 0, 0)):
    """Draws a clean UML block with a bold header and fields list."""
    draw.rectangle([x1, y1, x2, y2], fill=bg_color, outline=border_color, width=2)
    # Header divider (width must be integer in PIL)
    draw.line([x1, y1 + 25, x2, y1 + 25], fill=border_color, width=2)
    # Header title
    title_w = draw.textlength(title, font=font_bold)
    draw.text((x1 + (x2 - x1 - title_w)/2, y1 + 5), title, fill=(0, 0, 0), font=font_bold)
    
    # Fields
    curr_y = y1 + 30
    for f in fields:
        draw.text((x1 + 8, curr_y), f, fill=(0, 0, 0), font=font_regular)
        curr_y += 14

def draw_arrow(draw, x1, y1, x2, y2, label="", dashed=False, label_pos="above", color=(0, 0, 0)):
    """Draws a directed line with a sharp arrowhead and centered label."""
    if dashed:
        # Draw dashed line
        dx, dy = x2 - x1, y2 - y1
        length = (dx*dx + dy*dy) ** 0.5
        if length > 0:
            ux, uy = dx/length, dy/length
            dash_len = 5
            curr_len = 0
            while curr_len < length:
                sx = x1 + ux * curr_len
                sy = y1 + uy * curr_len
                ex = x1 + ux * min(curr_len + dash_len, length)
                ey = y1 + uy * min(curr_len + dash_len, length)
                draw.line([sx, sy, ex, ey], fill=color, width=1)
                curr_len += dash_len * 2
    else:
        draw.line([x1, y1, x2, y2], fill=color, width=2)
        
    # Draw Arrowhead
    dx, dy = x2 - x1, y2 - y1
    length = (dx*dx + dy*dy) ** 0.5
    if length > 0:
        ux, uy = dx/length, dy/length
        # Size of arrowhead
        al = 8
        # Left wing
        lx = x2 - ux * al + uy * (al/2)
        ly = y2 - uy * al - ux * (al/2)
        # Right wing
        rx = x2 - ux * al - uy * (al/2)
        ry = y2 - uy * al + ux * (al/2)
        draw.line([x2, y2, lx, ly], fill=color, width=2)
        draw.line([x2, y2, rx, ry], fill=color, width=2)
        
    # Label text
    if label:
        lx, ly = (x1 + x2)/2, (y1 + y2)/2
        txt_w = draw.textlength(label, font=font_small)
        if label_pos == "above":
            draw.text((lx - txt_w/2, ly - 13), label, fill=color, font=font_small)
        else:
            draw.text((lx - txt_w/2, ly + 4), label, fill=color, font=font_small)

def draw_ellipse(draw, cx, cy, rx, ry, text, bg_color=(255, 255, 255), border_color=(0, 0, 0)):
    """Draws an ellipse with centered text."""
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=bg_color, outline=border_color, width=2)
    txt_w = draw.textlength(text, font=font_bold)
    draw.text((cx - txt_w/2, cy - 6), text, fill=(0, 0, 0), font=font_bold)

def draw_diamond(draw, cx, cy, rx, ry, text, bg_color=(255, 255, 255), border_color=(0, 0, 0)):
    """Draws a decision diamond with centered text."""
    points = [
        (cx, cy - ry),  # Top
        (cx + rx, cy),  # Right
        (cx, cy + ry),  # Bottom
        (cx - rx, cy)   # Left
    ]
    draw.polygon(points, fill=bg_color, outline=border_color, width=2)
    txt_w = draw.textlength(text, font=font_bold)
    draw.text((cx - txt_w/2, cy - 6), text, fill=(0, 0, 0), font=font_bold)

def draw_actor(draw, cx, cy, name, color=(0, 0, 0)):
    """Draws a UML stick figure actor with label."""
    # Head
    draw.ellipse([cx - 8, cy - 30, cx + 8, cy - 14], fill=(255, 255, 255), outline=color, width=2)
    # Spine
    draw.line([cx, cy - 14, cx, cy + 10], fill=color, width=2)
    # Arms
    draw.line([cx - 15, cy - 8, cx + 15, cy - 8], fill=color, width=2)
    # Left leg
    draw.line([cx, cy + 10, cx - 12, cy + 28], fill=color, width=2)
    # Right leg
    draw.line([cx, cy + 10, cx + 12, cy + 28], fill=color, width=2)
    
    # Label
    txt_w = draw.textlength(name, font=font_bold)
    draw.text((cx - txt_w/2, cy + 34), name, fill=(0, 0, 0), font=font_bold)

# ---------------------------------------------------------
# 1. ENTITY RELATIONSHIP DIAGRAM (ERD)
# ---------------------------------------------------------
def make_erd():
    img = Image.new("RGB", (1600, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Title - exact user match
    draw.text((30, 20), "Entity Relationship Diagram", fill=(0, 0, 0), font=font_title)
    draw.line([30, 50, 1570, 50], fill=(0, 0, 0), width=2)
    
    # Tables Position Map
    draw_box(draw, 100, 100, 320, 280, "inquiries", ["id : VARCHAR(50) [PK]", "client_id : INT [FK]", "designer_id : INT [FK]", "name : VARCHAR(100)", "type : VARCHAR(100)", "budget : VARCHAR(50)", "status : VARCHAR(50)"])
    draw_box(draw, 500, 100, 720, 280, "users", ["id : INT [PK]", "first_name : VARCHAR(50)", "last_name : VARCHAR(50)", "email : VARCHAR(100)", "phone : VARCHAR(20)", "role : ENUM", "avatar_path : VARCHAR(255)"])
    draw_box(draw, 900, 100, 1120, 280, "inventory", ["id : INT [PK]", "designer_id : INT [FK]", "item_name : VARCHAR(100)", "quantity : INT", "unit_price : DECIMAL(15,2)", "project_id : VARCHAR(50) [FK]"])
    
    # Row 2
    draw_box(draw, 100, 400, 320, 580, "messages", ["id : INT [PK]", "sender_id : INT [FK]", "project_id : VARCHAR(50)", "text : TEXT", "created_at : TIMESTAMP", "is_read : TINYINT(1)"])
    draw_box(draw, 500, 400, 720, 600, "projects", ["id : VARCHAR(50) [PK]", "client_id : INT [FK]", "designer_id : INT [FK]", "name : VARCHAR(255)", "budget : DECIMAL(15,2)", "progress : INT", "status : VARCHAR(50)"])
    draw_box(draw, 900, 400, 1120, 560, "milestones", ["id : INT [PK]", "project_id : VARCHAR(50) [FK]", "title : VARCHAR(255)", "is_completed : TINYINT(1)"])
    
    # Row 3
    draw_box(draw, 100, 700, 320, 860, "project_expenses", ["id : INT [PK]", "project_id : VARCHAR(50) [FK]", "category : ENUM", "amount : DECIMAL(15,2)", "inventory_item_id : INT [FK]"])
    draw_box(draw, 500, 700, 720, 850, "payments", ["id : INT [PK]", "project_id : VARCHAR(50) [FK]", "amount : DECIMAL(15,2)", "payment_method : VARCHAR(50)"])
    draw_box(draw, 900, 700, 1120, 850, "files", ["id : INT [PK]", "project_id : VARCHAR(50) [FK]", "uploader_id : INT [FK]", "filename : VARCHAR(255)", "filepath : VARCHAR(255)"])
    
    # Draw Relationship Lines
    draw_arrow(draw, 500, 150, 320, 150, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 610, 280, 610, 400, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 720, 150, 900, 150, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 500, 260, 210, 400, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 720, 260, 1010, 700, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 720, 450, 900, 450, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 720, 580, 900, 720, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 610, 600, 610, 700, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 500, 580, 210, 700, "1 : M", color=(0, 0, 0))
    draw_arrow(draw, 900, 260, 260, 700, "1 : M", color=(0, 0, 0))
    
    img.save("scratch/diagrams/diagram_erd.png")

# ---------------------------------------------------------
# 2. USE CASE DIAGRAM
# ---------------------------------------------------------
def make_use_case():
    img = Image.new("RGB", (1600, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Title - exact user match
    draw.text((30, 20), "Use case Diagram", fill=(0, 0, 0), font=font_title)
    draw.line([30, 50, 1570, 50], fill=(0, 0, 0), width=2)
    
    # System boundary box
    draw.rectangle([350, 80, 1250, 920], fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    draw.text((370, 100), "System Boundary: DesignDesk Interior Suite", fill=(100, 116, 139), font=font_subtitle)
    
    # Actors
    draw_actor(draw, 150, 450, "Client / End User")
    draw_actor(draw, 1450, 450, "Interior Designer (Admin)")
    
    # Use cases
    use_cases = [
        ("UC-1: Browse Client Dashboard", 800, 180),
        ("UC-2: Submit Inquiry & Vision", 800, 280),
        ("UC-3: Track Project Milestones", 800, 380),
        ("UC-4: Upload & Share Blueprint Files", 800, 480),
        ("UC-5: Chat in Collaboration Workspace", 800, 580),
        ("UC-6: Record Billing Installments", 800, 680),
        ("UC-7: Audit Material Inventory", 800, 780),
        ("UC-8: Review Financial Report Summary", 800, 880)
    ]
    
    for text, cx, cy in use_cases:
        draw_ellipse(draw, cx, cy, 200, 30, text)
        
    # Associations
    draw.line([190, 420, 600, 180], fill=(0, 0, 0), width=2)
    draw.line([190, 430, 600, 280], fill=(0, 0, 0), width=2)
    draw.line([190, 440, 600, 380], fill=(0, 0, 0), width=2)
    draw.line([190, 450, 600, 480], fill=(0, 0, 0), width=2)
    draw.line([190, 460, 600, 580], fill=(0, 0, 0), width=2)
    
    draw.line([1410, 420, 1000, 180], fill=(0, 0, 0), width=2)
    draw.line([1410, 435, 1000, 380], fill=(0, 0, 0), width=2)
    draw.line([1410, 445, 1000, 480], fill=(0, 0, 0), width=2)
    draw.line([1410, 455, 1000, 580], fill=(0, 0, 0), width=2)
    draw.line([1410, 465, 1000, 680], fill=(0, 0, 0), width=2)
    draw.line([1410, 475, 1000, 780], fill=(0, 0, 0), width=2)
    draw.line([1410, 485, 1000, 880], fill=(0, 0, 0), width=2)
    
    img.save("scratch/diagrams/diagram_use_case.png")

# ---------------------------------------------------------
# 3. ACTIVITY DIAGRAM
# ---------------------------------------------------------
def make_activity():
    img = Image.new("RGB", (1600, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Title - exact user match
    draw.text((30, 20), "Activity Diagram", fill=(0, 0, 0), font=font_title)
    draw.line([30, 50, 1570, 50], fill=(0, 0, 0), width=2)
    
    # Start Node
    draw.ellipse([800 - 12, 100 - 12, 800 + 12, 100 + 12], fill=(0, 0, 0))
    draw_arrow(draw, 800, 112, 800, 160)
    
    # Action 1
    draw_ellipse(draw, 800, 190, 120, 30, "Submit Design Inquiry")
    draw_arrow(draw, 800, 220, 800, 270)
    
    # Decision Diamond
    draw_diamond(draw, 800, 330, 100, 60, "Evaluate Inquiry")
    
    # Decision Arrows
    draw_arrow(draw, 800, 390, 800, 480, "Approved")
    draw_arrow(draw, 900, 330, 1150, 330, "Declined")
    draw_ellipse(draw, 1270, 330, 120, 30, "Archive Prospect Ticket")
    
    # Action 2: Create Project Workspace
    draw_ellipse(draw, 800, 510, 130, 30, "Deploy Project Workspace")
    draw_arrow(draw, 800, 540, 800, 590)
    
    # Action 3: Assign designer pair
    draw_ellipse(draw, 800, 620, 130, 30, "Assign Designer & Client")
    draw_arrow(draw, 800, 650, 800, 700)
    
    # Action 4: Real-time track & design
    draw_ellipse(draw, 800, 730, 150, 30, "Milestone Tracking & Invoicing")
    draw_arrow(draw, 800, 760, 800, 810)
    
    # Action 5: Final Delivery
    draw_ellipse(draw, 800, 840, 120, 30, "Project Complete & Audit")
    draw_arrow(draw, 800, 870, 800, 920)
    
    # End Node
    draw.ellipse([800 - 15, 935 - 15, 800 + 15, 935 + 15], outline=(0, 0, 0), width=2)
    draw.ellipse([800 - 9, 935 - 9, 800 + 9, 935 + 9], fill=(0, 0, 0))
    
    # Reject End Node
    draw_arrow(draw, 1270, 360, 1270, 935)
    draw_arrow(draw, 1270, 935, 815, 935)
    
    img.save("scratch/diagrams/diagram_activity.png")

# ---------------------------------------------------------
# 4. SEQUENCE DIAGRAM
# ---------------------------------------------------------
def make_sequence():
    img = Image.new("RGB", (1600, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Title - exact user match
    draw.text((30, 20), "Sequence Diagram", fill=(0, 0, 0), font=font_title)
    draw.line([30, 50, 1570, 50], fill=(0, 0, 0), width=2)
    
    # Objects
    draw.rectangle([100, 100, 250, 150], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((120, 120), "Client User", fill=(0, 0, 0), font=font_bold)
    
    draw.rectangle([500, 100, 650, 150], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((515, 120), "Client View (HTML)", fill=(0, 0, 0), font=font_bold)
    
    draw.rectangle([900, 100, 1070, 150], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((915, 120), "Flask REST Backend", fill=(0, 0, 0), font=font_bold)
    
    draw.rectangle([1300, 100, 1470, 150], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((1320, 120), "MySQL Database", fill=(0, 0, 0), font=font_bold)
    
    # Lifelines
    draw_arrow(draw, 175, 150, 175, 900, dashed=True)
    draw_arrow(draw, 575, 150, 575, 900, dashed=True)
    draw_arrow(draw, 985, 150, 985, 900, dashed=True)
    draw_arrow(draw, 1385, 150, 1385, 900, dashed=True)
    
    # Sequence lines
    draw_arrow(draw, 175, 200, 575, 200, "1. Click View Project Workspace")
    draw_arrow(draw, 575, 300, 985, 300, "2. GET /api/projects/<pid>")
    draw_arrow(draw, 985, 400, 1385, 400, "3. SELECT * FROM projects WHERE id = pid")
    draw_arrow(draw, 1385, 520, 985, 520, "4. Return schema record values", dashed=True)
    draw_arrow(draw, 985, 640, 575, 640, "5. Response payload (JSON)", dashed=True)
    draw_arrow(draw, 575, 760, 175, 760, "6. Render UI Portfolio & Financial cards", dashed=True)
    
    img.save("scratch/diagrams/diagram_sequence.png")

# ---------------------------------------------------------
# 5. DEPLOYMENT DIAGRAM
# ---------------------------------------------------------
def make_deployment():
    img = Image.new("RGB", (1600, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Title - exact user match
    draw.text((30, 20), "Deployment Diagram", fill=(0, 0, 0), font=font_title)
    draw.line([30, 50, 1570, 50], fill=(0, 0, 0), width=2)
    
    # 3D Node box mock: client node
    draw.rectangle([100, 200, 450, 750], fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    draw.polygon([(100, 200), (130, 170), (480, 170), (450, 200)], fill=(240, 240, 240), outline=(0, 0, 0))
    draw.polygon([(450, 200), (480, 170), (480, 720), (450, 750)], fill=(220, 220, 220), outline=(0, 0, 0))
    
    # Label Client
    draw.text((120, 220), "<<Device Node>>", fill=(100, 116, 139), font=font_bold)
    draw.text((120, 240), "Client Hardware PC/Tablet", fill=(0, 0, 0), font=font_subtitle)
    draw.rectangle([130, 320, 420, 520], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((150, 340), "<<Execution Component>>", fill=(100, 116, 139), font=font_small)
    draw.text((150, 365), "Modern Web Browser", fill=(0, 0, 0), font=font_bold)
    draw.text((150, 400), "- HTML5 / CSS3 Layouts", fill=(0, 0, 0), font=font_regular)
    draw.text((150, 425), "- Vanilla JavaScript Controller", fill=(0, 0, 0), font=font_regular)
    
    # Application Server Node
    draw.rectangle([600, 200, 950, 750], fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    draw.polygon([(600, 200), (630, 170), (980, 170), (950, 200)], fill=(240, 240, 240), outline=(0, 0, 0))
    draw.polygon([(950, 200), (980, 170), (980, 720), (950, 750)], fill=(220, 220, 220), outline=(0, 0, 0))
    
    draw.text((620, 220), "<<Execution Server>>", fill=(100, 116, 139), font=font_bold)
    draw.text((620, 240), "Flask REST App Host", fill=(0, 0, 0), font=font_subtitle)
    draw.rectangle([630, 320, 920, 520], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((650, 340), "<<WSGI Component>>", fill=(100, 116, 139), font=font_small)
    draw.text((650, 365), "Flask Backend Server Engine", fill=(0, 0, 0), font=font_bold)
    draw.text((650, 400), "- Python 3.10 Runtime Environment", fill=(0, 0, 0), font=font_regular)
    draw.text((650, 425), "- REST API Controllers (app.py)", fill=(0, 0, 0), font=font_regular)
    draw.text((650, 450), "- Secure Session & Upload API", fill=(0, 0, 0), font=font_regular)
    
    # Database Node
    draw.rectangle([1100, 200, 1450, 750], fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    draw.polygon([(1100, 200), (1130, 170), (1480, 170), (1450, 200)], fill=(240, 240, 240), outline=(0, 0, 0))
    draw.polygon([(1450, 200), (1480, 170), (1480, 720), (1450, 750)], fill=(220, 220, 220), outline=(0, 0, 0))
    
    draw.text((1120, 220), "<<DBMS Host Server>>", fill=(100, 116, 139), font=font_bold)
    draw.text((1120, 240), "MySQL Relational System", fill=(0, 0, 0), font=font_subtitle)
    draw.rectangle([1130, 320, 1420, 520], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((1150, 340), "<<Relational System Schema>>", fill=(100, 116, 139), font=font_small)
    draw.text((1150, 365), "db_workbench_app Schema", fill=(0, 0, 0), font=font_bold)
    draw.text((1150, 400), "- InnoDB Transaction engine", fill=(0, 0, 0), font=font_regular)
    draw.text((1150, 425), "- 9 Relational tables grid", fill=(0, 0, 0), font=font_regular)
    
    # Protocols and connections
    draw_arrow(draw, 450, 400, 600, 400, "HTTP / HTTPS (REST requests)")
    draw_arrow(draw, 950, 400, 1100, 400, "MySQL Connection (Port 3306)")
    
    img.save("scratch/diagrams/diagram_deployment.png")

# ---------------------------------------------------------
# 6. MODULE HIERARCHY DIAGRAM
# ---------------------------------------------------------
def make_module_hierarchy():
    img = Image.new("RGB", (1600, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Title - exact user match
    draw.text((30, 20), "Module Hierarchy Diagram", fill=(0, 0, 0), font=font_title)
    draw.line([30, 50, 1570, 50], fill=(0, 0, 0), width=2)
    
    # Layer 1
    draw.rectangle([50, 80, 1550, 240], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((70, 100), "CLIENT VIEW LAYER (Frontend Client Interfaces)", fill=(100, 116, 139), font=font_bold)
    
    draw_box(draw, 100, 130, 280, 220, "clients.html", ["Client Profile grid", "Project assigner cards"])
    draw_box(draw, 340, 130, 520, 220, "projects.html", ["Milestone Gantt trackers", "Architectural measurements"])
    draw_box(draw, 580, 130, 760, 220, "messages.html", ["Designer-client messages", "Visual asset attachments"])
    draw_box(draw, 820, 130, 1000, 220, "inventory.html", ["Material stock forms", "Unit pricing catalog"])
    draw_box(draw, 1060, 130, 1240, 220, "inquiries.html", ["Visual client pitch decks", "Status approval selectors"])
    draw_box(draw, 1300, 130, 1480, 220, "index.html", ["Visual designer metrics", "Sales margin reports"])
    
    # Layer 2
    draw.rectangle([50, 360, 1550, 520], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((70, 380), "REST CONTROLLERS & ENDPOINTS (Flask API Gateway - app.py)", fill=(100, 116, 139), font=font_bold)
    
    draw_box(draw, 200, 410, 450, 500, "Auth & Security Service", ["/api/login, /api/register", "Session cookie state validation"])
    draw_box(draw, 500, 410, 750, 500, "Workspace Controller", ["/api/projects, /api/milestones", "Interactive blueprint blueprints"])
    draw_box(draw, 800, 410, 1050, 500, "Financial Billing Controller", ["/api/payments, /api/expenses", "Zebra report ledger sheets"])
    draw_box(draw, 1100, 410, 1350, 500, "Inventory Resource Controller", ["/api/inventory", "Stock catalog adjustment endpoints"])
    
    # Layer 3
    draw.rectangle([50, 680, 1550, 840], fill=(248, 250, 252), outline=(0, 0, 0), width=2)
    draw.text((70, 700), "DATA ACCESS LAYER (Relational Database Persistent Engine)", fill=(100, 116, 139), font=font_bold)
    
    draw_box(draw, 350, 730, 650, 820, "PyMySQL Connector Service", ["SQL connection driver", "Database cursor query dispatcher", "Hashed credential checker"])
    draw_box(draw, 900, 730, 1200, 820, "MySQL 8.0 Engine (db_workbench_app)", ["9 Relational schema tables", "InnoDB foreign keys restrict integrity", "Indexes lookup optimization"])
    
    # Connect
    draw_arrow(draw, 800, 240, 800, 360, "Asynchronous API JSON Queries")
    draw_arrow(draw, 800, 520, 800, 680, "Raw Parameterized Queries")
    
    img.save("scratch/diagrams/diagram_module_hierarchy.png")

# ---------------------------------------------------------
# 7. CLASS DIAGRAM
# ---------------------------------------------------------
def make_class_diagram():
    img = Image.new("RGB", (1600, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Title - exact user match
    draw.text((30, 20), "Class diagram", fill=(0, 0, 0), font=font_title)
    draw.line([30, 50, 1570, 50], fill=(0, 0, 0), width=2)
    
    # Class: User
    draw_box(draw, 100, 100, 350, 280, "User", [
        "+ id : int [PK]",
        "+ first_name : str",
        "+ email : str [UNI]",
        "+ role : str",
        "+ avatar_path : str",
        "--------------------",
        "+ register() : bool",
        "+ authenticate() : bool"
    ])
    
    # Class: Project
    draw_box(draw, 500, 100, 750, 310, "Project", [
        "+ id : str [PK]",
        "+ client_id : int [FK]",
        "+ designer_id : int [FK]",
        "+ name : str",
        "+ budget : decimal",
        "+ progress : int",
        "+ status : str",
        "--------------------",
        "+ create() : bool",
        "+ update_progress() : int",
        "+ get_financials() : dict"
    ])
    
    # Class: Payment
    draw_box(draw, 900, 100, 1150, 270, "Payment", [
        "+ id : int [PK]",
        "+ project_id : str [FK]",
        "+ amount : decimal",
        "+ payment_method : str",
        "--------------------",
        "+ record() : bool",
        "+ get_receipt() : dict"
    ])
    
    # Class: Inquiry
    draw_box(draw, 100, 500, 350, 700, "Inquiry", [
        "+ id : str [PK]",
        "+ client_id : int [FK]",
        "+ designer_id : int [FK]",
        "+ budget : str",
        "+ status : str",
        "--------------------",
        "+ submit() : bool",
        "+ approve() : bool"
    ])
    
    # Class: Inventory
    draw_box(draw, 500, 500, 750, 690, "Inventory", [
        "+ id : int [PK]",
        "+ designer_id : int [FK]",
        "+ item_name : str",
        "+ quantity : int",
        "+ unit_price : decimal",
        "--------------------",
        "+ adjust_stock() : int",
        "+ check_availability() : bool"
    ])
    
    # Class: Message
    draw_box(draw, 900, 500, 1150, 670, "Message", [
        "+ id : int [PK]",
        "+ sender_id : int [FK]",
        "+ project_id : str",
        "+ text : str",
        "--------------------",
        "+ send() : bool",
        "+ mark_as_read() : bool"
    ])
    
    # Draw Class Dependencies and Associations
    draw_arrow(draw, 350, 160, 500, 160, "1..* pair")
    draw_arrow(draw, 750, 160, 900, 160, "1..* pays")
    draw_arrow(draw, 225, 280, 225, 500, "1..* requests")
    draw_arrow(draw, 575, 310, 575, 500, "1..* audits")
    draw_arrow(draw, 750, 280, 930, 500, "1..* writes")
    
    img.save("scratch/diagrams/diagram_class.png")

if __name__ == "__main__":
    make_erd()
    make_use_case()
    make_activity()
    make_sequence()
    make_deployment()
    make_module_hierarchy()
    make_class_diagram()
    print("All 7 crisp architectural diagrams successfully drawn using PIL!")
