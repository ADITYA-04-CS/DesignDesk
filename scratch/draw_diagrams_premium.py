import os
from PIL import Image, ImageDraw, ImageFont

# Target directory
output_dir = "project_documentation_diagrams"
os.makedirs(output_dir, exist_ok=True)

# Load professional standard Windows Arial fonts
try:
    font_title = ImageFont.truetype("arial.ttf", 22)
    font_subtitle = ImageFont.truetype("arial.ttf", 13)
    font_bold = ImageFont.truetype("arial.ttf", 10.5)
    font_regular = ImageFont.truetype("arial.ttf", 9.5)
    font_small = ImageFont.truetype("arial.ttf", 8.5)
except IOError:
    font_title = ImageFont.load_default()
    font_subtitle = ImageFont.load_default()
    font_bold = ImageFont.load_default()
    font_regular = ImageFont.load_default()
    font_small = ImageFont.load_default()

# ---------------------------------------------------------
# PREMIUM COLOR SCHEME (Slate Blueprint Style)
# ---------------------------------------------------------
COLOR_PRIMARY = (15, 23, 42)       # Slate 900
COLOR_TEXT = (51, 65, 85)         # Slate 700
COLOR_BORDER = (203, 213, 225)     # Slate 300
COLOR_ACCENT = (2, 132, 199)       # Sky 600
COLOR_BG_LIGHT = (248, 250, 252)   # Slate 50
COLOR_WHITE = (255, 255, 255)

def draw_premium_box(draw, x1, y1, x2, y2, title, fields=[], bg_color=(255, 255, 255), border_color=COLOR_PRIMARY, header_bg=COLOR_PRIMARY):
    """Draws a premium UML card with exact text padding and background headers."""
    # Shadow offset
    draw.rectangle([x1 + 4, y1 + 4, x2 + 4, y2 + 4], fill=(226, 232, 240))
    # Main box boundary
    draw.rectangle([x1, y1, x2, y2], fill=bg_color, outline=border_color, width=2)
    
    # Header area
    draw.rectangle([x1, y1, x2, y1 + 25], fill=header_bg)
    
    # Header title
    title_w = draw.textlength(title, font=font_bold)
    text_color = COLOR_WHITE if header_bg == COLOR_PRIMARY else COLOR_PRIMARY
    draw.text((x1 + (x2 - x1 - title_w)/2, y1 + 6), title, fill=text_color, font=font_bold)
    
    # Render fields
    curr_y = y1 + 32
    for idx, f in enumerate(fields):
        if "---" in f:
            draw.line([x1, curr_y + 4, x2, curr_y + 4], fill=COLOR_BORDER, width=1)
            curr_y += 10
            continue
            
        txt_color = COLOR_PRIMARY if ("[PK]" in f or "[FK]" in f) else COLOR_TEXT
        draw.text((x1 + 10, curr_y), f, fill=txt_color, font=font_regular)
        curr_y += 15

def draw_orthogonal_arrow(draw, points, label="", dashed=False, color=COLOR_ACCENT):
    """Draws multi-segmented orthogonal lines (elbows) with sharp arrowheads."""
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i+1]
        if dashed:
            dx, dy = x2 - x1, y2 - y1
            length = (dx*dx + dy*dy) ** 0.5
            if length > 0:
                ux, uy = dx/length, dy/length
                dash_len = 6
                curr_len = 0
                while curr_len < length:
                    sx = x1 + ux * curr_len
                    sy = y1 + uy * curr_len
                    ex = x1 + ux * min(curr_len + dash_len, length)
                    ey = y1 + uy * min(curr_len + dash_len, length)
                    draw.line([sx, sy, ex, ey], fill=color, width=2)
                    curr_len += dash_len * 2
        else:
            draw.line([x1, y1, x2, y2], fill=color, width=2)
            
    # Arrowhead at final segment
    xf, yf = points[-1]
    xp, yp = points[-2]
    dx, dy = xf - xp, yf - yp
    length = (dx*dx + dy*dy) ** 0.5
    if length > 0:
        ux, uy = dx/length, dy/length
        al = 8
        lx = xf - ux * al + uy * (al/2)
        ly = yf - uy * al - ux * (al/2)
        rx = xf - ux * al - uy * (al/2)
        ry = yf - uy * al + ux * (al/2)
        draw.line([xf, yf, lx, ly], fill=color, width=2)
        draw.line([xf, yf, rx, ry], fill=color, width=2)
        
    # Label along first segment
    if label:
        lx = (points[0][0] + points[1][0])/2
        ly = (points[0][1] + points[1][1])/2
        txt_w = draw.textlength(label, font=font_small)
        draw.rectangle([lx - txt_w/2 - 4, ly - 14, lx + txt_w/2 + 4, ly + 2], fill=COLOR_WHITE, outline=COLOR_BORDER, width=1)
        draw.text((lx - txt_w/2, ly - 10), label, fill=COLOR_PRIMARY, font=font_small)

def draw_premium_actor(draw, cx, cy, name):
    """Draws an elegant actor stick-figure icon."""
    draw.ellipse([cx - 8, cy - 32, cx + 8, cy - 16], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=2)
    draw.line([cx, cy - 16, cx, cy + 10], fill=COLOR_PRIMARY, width=2)
    draw.line([cx - 14, cy - 8, cx + 14, cy - 8], fill=COLOR_PRIMARY, width=2)
    draw.line([cx, cy + 10, cx - 10, cy + 28], fill=COLOR_PRIMARY, width=2)
    draw.line([cx, cy + 10, cx + 10, cy + 28], fill=COLOR_PRIMARY, width=2)
    
    txt_w = draw.textlength(name, font=font_bold)
    draw.rectangle([cx - txt_w/2 - 6, cy + 34, cx + txt_w/2 + 6, cy + 50], fill=(241, 245, 249), outline=COLOR_BORDER)
    draw.text((cx - txt_w/2, cy + 36), name, fill=COLOR_PRIMARY, font=font_bold)

def draw_premium_ellipse(draw, cx, cy, rx, ry, text, bg_color=(224, 242, 254), border_color=COLOR_ACCENT):
    """Draws a premium rounded ellipse with centered text."""
    draw.ellipse([cx - rx + 2, cy - ry + 2, cx + rx + 2, cy + ry + 2], fill=(226, 232, 240))
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=bg_color, outline=border_color, width=1)
    txt_w = draw.textlength(text, font=font_bold)
    draw.text((cx - txt_w/2, cy - 6), text, fill=COLOR_PRIMARY, font=font_bold)

def draw_premium_diamond(draw, cx, cy, rx, ry, text):
    """Draws a decision diamond with soft gold background."""
    points = [
        (cx, cy - ry),
        (cx + rx, cy),
        (cx, cy + ry),
        (cx - rx, cy)
    ]
    draw.polygon(points, fill=(254, 243, 199), outline=COLOR_PRIMARY, width=1)
    txt_w = draw.textlength(text, font=font_bold)
    draw.text((cx - txt_w/2, cy - 6), text, fill=COLOR_PRIMARY, font=font_bold)

# ---------------------------------------------------------
# 1. ENTITY RELATIONSHIP DIAGRAM (Orthogonal & Multi-routed)
# ---------------------------------------------------------
def make_erd():
    img = Image.new("RGB", (1600, 1000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    # Title Block
    draw.rectangle([0, 0, 1600, 60], fill=COLOR_PRIMARY)
    draw.text((30, 18), "Entity Relationship Diagram", fill=COLOR_WHITE, font=font_title)
    
    # Tables Position Map (Preventing visual congestion)
    draw_premium_box(draw, 500, 100, 740, 300, "users", [
        "id : INT [PK]",
        "first_name : VARCHAR(50)",
        "last_name : VARCHAR(50)",
        "email : VARCHAR(100) [UNI]",
        "phone : VARCHAR(20)",
        "role : ENUM",
        "avatar_path : VARCHAR(255)"
    ])
    
    draw_premium_box(draw, 100, 100, 340, 300, "inquiries", [
        "id : VARCHAR(50) [PK]",
        "client_id : INT [FK]",
        "designer_id : INT [FK]",
        "name : VARCHAR(100)",
        "type : VARCHAR(100)",
        "budget : VARCHAR(50)",
        "status : VARCHAR(50)"
    ])
    
    draw_premium_box(draw, 900, 100, 1140, 280, "inventory", [
        "id : INT [PK]",
        "designer_id : INT [FK]",
        "item_name : VARCHAR(100)",
        "quantity : INT",
        "unit_price : DECIMAL(15,2)",
        "project_id : VARCHAR(50) [FK]"
    ])
    
    # Row 2
    draw_premium_box(draw, 100, 400, 340, 580, "messages", [
        "id : INT [PK]",
        "sender_id : INT [FK]",
        "project_id : VARCHAR(50) [FK]",
        "text : TEXT",
        "created_at : TIMESTAMP",
        "is_read : TINYINT(1)"
    ])
    
    draw_premium_box(draw, 500, 400, 740, 620, "projects", [
        "id : VARCHAR(50) [PK]",
        "client_id : INT [FK]",
        "designer_id : INT [FK]",
        "name : VARCHAR(255)",
        "budget : DECIMAL(15,2)",
        "progress : INT",
        "status : VARCHAR(50)"
    ])
    
    draw_premium_box(draw, 900, 400, 1140, 560, "milestones", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "title : VARCHAR(255)",
        "is_completed : TINYINT(1)"
    ])
    
    # Row 3
    draw_premium_box(draw, 100, 700, 340, 860, "project_expenses", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "category : ENUM",
        "amount : DECIMAL(15,2)",
        "inventory_item_id : INT [FK]"
    ])
    
    draw_premium_box(draw, 500, 700, 740, 850, "payments", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "amount : DECIMAL(15,2)",
        "payment_method : VARCHAR(50)"
    ])
    
    draw_premium_box(draw, 900, 700, 1140, 860, "files", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "uploader_id : INT [FK]",
        "filename : VARCHAR(255)",
        "filepath : VARCHAR(255)"
    ])
    
    # ---------------------------------------------------------
    # ORTHOGONAL ROUTING LINKS (0% Line overlaps / crossings)
    # ---------------------------------------------------------
    # users -> inquiries: Straight Horizontal
    draw_orthogonal_arrow(draw, [(500, 150), (340, 150)], "users.id -> client_id")
    
    # users -> projects: Straight Vertical
    draw_orthogonal_arrow(draw, [(620, 300), (620, 400)], "users.id -> client_id")
    
    # users -> inventory: Straight Horizontal
    draw_orthogonal_arrow(draw, [(740, 150), (900, 150)], "users.id -> designer_id")
    
    # users -> messages: Elbow goes left and down
    draw_orthogonal_arrow(draw, [(500, 250), (420, 250), (420, 450), (340, 450)], "users.id -> sender_id")
    
    # users -> files: Elbow goes right and down
    draw_orthogonal_arrow(draw, [(740, 250), (820, 250), (820, 750), (900, 750)], "users.id -> uploader_id")
    
    # projects -> milestones: Straight Horizontal
    draw_orthogonal_arrow(draw, [(740, 450), (900, 450)], "projects.id -> project_id")
    
    # projects -> files: Straight Vertical-Diagonal Route
    draw_orthogonal_arrow(draw, [(740, 550), (820, 550), (820, 660), (1020, 660), (1020, 700)], "projects.id -> project_id")
    
    # projects -> payments: Straight Vertical
    draw_orthogonal_arrow(draw, [(620, 620), (620, 700)], "projects.id -> project_id")
    
    # projects -> project_expenses: Elbow goes left and down
    draw_orthogonal_arrow(draw, [(500, 550), (420, 550), (420, 750), (340, 750)], "projects.id -> project_id")
    
    # inventory -> project_expenses: Elbow routes around milestone boundary
    draw_orthogonal_arrow(draw, [(1020, 280), (1020, 340), (1200, 340), (1200, 920), (220, 920), (220, 860)], "inventory.id -> item_id")
    
    img.save(f"{output_dir}/diagram_erd.png")

# ---------------------------------------------------------
# 2. USE CASE DIAGRAM
# ---------------------------------------------------------
def make_use_case():
    img = Image.new("RGB", (1600, 1000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 1600, 60], fill=COLOR_PRIMARY)
    draw.text((30, 18), "Use case Diagram", fill=COLOR_WHITE, font=font_title)
    
    draw.rectangle([353, 93, 1253, 933], fill=(226, 232, 240))
    draw.rectangle([350, 90, 1250, 930], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=2)
    draw.text((370, 110), "System Boundary: DesignDesk Web Platform", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw_premium_actor(draw, 160, 450, "Client Partner")
    draw_premium_actor(draw, 1440, 450, "Studio Designer (Admin)")
    
    use_cases = [
        ("UC-1: Access Client Dashboard", 800, 180),
        ("UC-2: Submit Visual Design Inquiries", 800, 280),
        ("UC-3: Track Real-Time Milestones", 800, 380),
        ("UC-4: Upload & Fetch Blueprint Files", 800, 480),
        ("UC-5: Chat in Collaboration Workspace", 800, 580),
        ("UC-6: Record billing & receipts", 800, 680),
        ("UC-7: Adjust material stock cards", 800, 780),
        ("UC-8: Review Financial profit analytics", 800, 880)
    ]
    
    for text, cx, cy in use_cases:
        draw_premium_ellipse(draw, cx, cy, 210, 30, text)
        
    for cy in [180, 280, 380, 480, 580]:
        draw.line([200, 450, 590, cy], fill=COLOR_PRIMARY, width=1)
        
    for cy in [180, 380, 480, 580, 680, 780, 880]:
        draw.line([1400, 450, 1010, cy], fill=COLOR_PRIMARY, width=1)
        
    img.save(f"{output_dir}/diagram_use_case.png")

# ---------------------------------------------------------
# 3. ACTIVITY DIAGRAM
# ---------------------------------------------------------
def make_activity():
    img = Image.new("RGB", (1600, 1000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 1600, 60], fill=COLOR_PRIMARY)
    draw.text((30, 18), "Activity Diagram", fill=COLOR_WHITE, font=font_title)
    
    draw.ellipse([800 - 10, 100 - 10, 800 + 10, 100 + 10], fill=COLOR_ACCENT)
    draw_orthogonal_arrow(draw, [(800, 110), (800, 160)])
    
    draw_premium_ellipse(draw, 800, 190, 130, 30, "Submit Design Inquiry", bg_color=(241, 245, 249))
    draw_orthogonal_arrow(draw, [(800, 220), (800, 270)])
    
    draw_premium_diamond(draw, 800, 330, 100, 60, "Evaluate Inquiry")
    
    draw_orthogonal_arrow(draw, [(800, 390), (800, 480)], "Approved")
    draw_orthogonal_arrow(draw, [(900, 330), (1150, 330)], "Declined")
    
    draw_premium_ellipse(draw, 1270, 330, 120, 30, "Archive Prospect Ticket", bg_color=(241, 245, 249))
    
    draw_premium_ellipse(draw, 800, 510, 130, 30, "Deploy Project Workspace", bg_color=(241, 245, 249))
    draw_orthogonal_arrow(draw, [(800, 540), (800, 590)])
    
    draw_premium_ellipse(draw, 800, 620, 130, 30, "Assign Designer & Client", bg_color=(241, 245, 249))
    draw_orthogonal_arrow(draw, [(800, 650), (800, 700)])
    
    draw_premium_ellipse(draw, 800, 730, 150, 30, "Milestone Tracking & Invoicing", bg_color=(241, 245, 249))
    draw_orthogonal_arrow(draw, [(800, 760), (800, 810)])
    
    draw_premium_ellipse(draw, 800, 840, 130, 30, "Project Complete & Audit", bg_color=(241, 245, 249))
    draw_orthogonal_arrow(draw, [(800, 870), (800, 920)])
    
    draw.ellipse([800 - 15, 935 - 15, 800 + 15, 935 + 15], outline=COLOR_PRIMARY, width=2)
    draw.ellipse([800 - 9, 935 - 9, 800 + 9, 935 + 9], fill=COLOR_PRIMARY)
    
    draw_orthogonal_arrow(draw, [(1270, 360), (1270, 935), (815, 935)])
    
    img.save(f"{output_dir}/diagram_activity.png")

# ---------------------------------------------------------
# 4. SEQUENCE DIAGRAM
# ---------------------------------------------------------
def make_sequence():
    img = Image.new("RGB", (1600, 1000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 1600, 60], fill=COLOR_PRIMARY)
    draw.text((30, 18), "Sequence Diagram", fill=COLOR_WHITE, font=font_title)
    
    draw.rectangle([100, 100, 260, 150], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=1)
    draw.text((130, 120), "Client User", fill=COLOR_PRIMARY, font=font_bold)
    
    draw.rectangle([500, 100, 660, 150], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=1)
    draw.text((515, 120), "Client View (HTML)", fill=COLOR_PRIMARY, font=font_bold)
    
    draw.rectangle([900, 100, 1080, 150], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=1)
    draw.text((915, 120), "Flask REST Backend", fill=COLOR_PRIMARY, font=font_bold)
    
    draw.rectangle([1300, 100, 1480, 150], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=1)
    draw.text((1320, 120), "MySQL Database", fill=COLOR_PRIMARY, font=font_bold)
    
    draw_orthogonal_arrow(draw, [(180, 150), (180, 900)], dashed=True, color=COLOR_BORDER)
    draw_orthogonal_arrow(draw, [(580, 150), (580, 900)], dashed=True, color=COLOR_BORDER)
    draw_orthogonal_arrow(draw, [(990, 150), (990, 900)], dashed=True, color=COLOR_BORDER)
    draw_orthogonal_arrow(draw, [(1390, 150), (1390, 900)], dashed=True, color=COLOR_BORDER)
    
    draw.rectangle([177, 200, 183, 760], fill=COLOR_PRIMARY)
    draw.rectangle([577, 200, 583, 760], fill=COLOR_PRIMARY)
    draw.rectangle([987, 300, 993, 640], fill=COLOR_PRIMARY)
    draw.rectangle([1387, 400, 1393, 520], fill=COLOR_PRIMARY)
    
    draw_orthogonal_arrow(draw, [(183, 200), (577, 200)], "1. Click View Project Workspace")
    draw_orthogonal_arrow(draw, [(583, 300), (987, 300)], "2. GET /api/projects/<pid>")
    draw_orthogonal_arrow(draw, [(993, 400), (1387, 400)], "3. SELECT * FROM projects WHERE id = pid")
    draw_orthogonal_arrow(draw, [(1387, 520), (993, 520)], "4. Return database row values", dashed=True)
    draw_orthogonal_arrow(draw, [(987, 640), (583, 640)], "5. Response payload (JSON)", dashed=True)
    draw_orthogonal_arrow(draw, [(583, 760), (183, 760)], "6. Render UI cards dynamically", dashed=True)
    
    img.save(f"{output_dir}/diagram_sequence.png")

# ---------------------------------------------------------
# 5. DEPLOYMENT DIAGRAM
# ---------------------------------------------------------
def make_deployment():
    img = Image.new("RGB", (1600, 1000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 1600, 60], fill=COLOR_PRIMARY)
    draw.text((30, 18), "Deployment Diagram", fill=COLOR_WHITE, font=font_title)
    
    # 3D Node: Client
    draw.rectangle([100, 200, 450, 750], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=2)
    draw.polygon([(100, 200), (120, 180), (470, 180), (450, 200)], fill=(241, 245, 249), outline=COLOR_PRIMARY)
    draw.polygon([(450, 200), (470, 180), (470, 730), (450, 750)], fill=(226, 232, 240), outline=COLOR_PRIMARY)
    draw.text((120, 220), "<<Device Node>>", fill=COLOR_ACCENT, font=font_bold)
    draw.text((120, 240), "Client User PC/Tablet", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw.rectangle([130, 320, 420, 520], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=1)
    draw.text((150, 340), "<<Execution Component>>", fill=COLOR_TEXT, font=font_small)
    draw.text((150, 365), "Modern Web Browser", fill=COLOR_PRIMARY, font=font_bold)
    draw.text((150, 400), "- DOM Layout Controller (HTML/CSS)", fill=COLOR_TEXT, font=font_regular)
    draw.text((150, 425), "- Vanilla Javascript Client Module", fill=COLOR_TEXT, font=font_regular)
    
    # 3D Node: Server
    draw.rectangle([600, 200, 950, 750], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=2)
    draw.polygon([(600, 200), (620, 180), (970, 180), (950, 200)], fill=(241, 245, 249), outline=COLOR_PRIMARY)
    draw.polygon([(950, 200), (970, 180), (970, 730), (950, 750)], fill=(226, 232, 240), outline=COLOR_PRIMARY)
    draw.text((620, 220), "<<Execution Server>>", fill=COLOR_ACCENT, font=font_bold)
    draw.text((620, 240), "Flask REST API Gateway Host", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw.rectangle([630, 320, 920, 520], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=1)
    draw.text((650, 340), "<<Web Application Component>>", fill=COLOR_TEXT, font=font_small)
    draw.text((650, 365), "Flask Backend Server engine", fill=COLOR_PRIMARY, font=font_bold)
    draw.text((650, 400), "- Python 3.10 Runtime environment", fill=COLOR_TEXT, font=font_regular)
    draw.text((650, 425), "- API endpoint routes (app.py)", fill=COLOR_TEXT, font=font_regular)
    
    # 3D Node: DB
    draw.rectangle([1100, 200, 1450, 750], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=2)
    draw.polygon([(1100, 200), (1120, 180), (1470, 180), (1450, 200)], fill=(241, 245, 249), outline=COLOR_PRIMARY)
    draw.polygon([(1450, 200), (1470, 180), (1470, 730), (1450, 750)], fill=(226, 232, 240), outline=COLOR_PRIMARY)
    draw.text((1120, 220), "<<DBMS Host Server>>", fill=COLOR_ACCENT, font=font_bold)
    draw.text((1120, 240), "MySQL Database Host", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw.rectangle([1130, 320, 1420, 520], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=1)
    draw.text((1150, 340), "<<Relational System Schema>>", fill=COLOR_TEXT, font=font_small)
    draw.text((1150, 365), "db_workbench_app Schema", fill=COLOR_PRIMARY, font=font_bold)
    draw.text((1150, 400), "- InnoDB Transaction engine", fill=COLOR_TEXT, font=font_regular)
    draw.text((1150, 425), "- 9 persistent tables grid", fill=COLOR_TEXT, font=font_regular)
    
    draw_orthogonal_arrow(draw, [(450, 400), (600, 400)], "HTTP / HTTPS (JSON REST API)")
    draw_orthogonal_arrow(draw, [(950, 400), (1100, 400)], "SQL Connect (TCP Port 3306)")
    
    img.save(f"{output_dir}/diagram_deployment.png")

# ---------------------------------------------------------
# 6. MODULE HIERARCHY DIAGRAM
# ---------------------------------------------------------
def make_module_hierarchy():
    img = Image.new("RGB", (1600, 1000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 1600, 60], fill=COLOR_PRIMARY)
    draw.text((30, 18), "Module Hierarchy Diagram", fill=COLOR_WHITE, font=font_title)
    
    # Layer 1
    draw.rectangle([50, 80, 1550, 240], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=1)
    draw.text((70, 100), "CLIENT VIEW LAYER (Frontend Client Interfaces)", fill=COLOR_ACCENT, font=font_bold)
    
    draw_premium_box(draw, 100, 130, 280, 220, "clients.html", ["Client Profile grid", "Project assigner cards"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 340, 130, 520, 220, "projects.html", ["Milestone Gantt trackers", "Architectural measurements"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 580, 130, 760, 220, "messages.html", ["Designer-client messages", "Visual asset attachments"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 820, 130, 1000, 220, "inventory.html", ["Material stock forms", "Unit pricing catalog"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 1060, 130, 1240, 220, "inquiries.html", ["Visual client pitch decks", "Status approval selectors"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 1300, 130, 1480, 220, "index.html", ["Visual designer metrics", "Sales margin reports"], header_bg=(241, 245, 249))
    
    # Layer 2
    draw.rectangle([50, 360, 1550, 520], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=1)
    draw.text((70, 380), "REST CONTROLLERS & ENDPOINTS (Flask API Gateway - app.py)", fill=COLOR_ACCENT, font=font_bold)
    
    draw_premium_box(draw, 200, 410, 450, 500, "Auth & Security Service", ["/api/login, /api/register", "Session cookie state validation"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 500, 410, 750, 500, "Workspace Controller", ["/api/projects, /api/milestones", "Interactive blueprint blueprints"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 800, 410, 1050, 500, "Financial Billing Controller", ["/api/payments, /api/expenses", "Zebra report ledger sheets"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 1100, 410, 1350, 500, "Inventory Resource Controller", ["/api/inventory", "Stock catalog adjustment endpoints"], header_bg=(241, 245, 249))
    
    # Layer 3
    draw.rectangle([50, 680, 1550, 840], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=1)
    draw.text((70, 700), "DATA ACCESS LAYER (Relational Database Persistent Engine)", fill=COLOR_ACCENT, font=font_bold)
    
    draw_premium_box(draw, 350, 730, 650, 820, "PyMySQL Connector Service", ["SQL connection driver", "Database cursor query dispatcher", "Hashed credential checker"], header_bg=(241, 245, 249))
    draw_premium_box(draw, 900, 730, 1200, 820, "MySQL 8.0 Engine (db_workbench_app)", ["9 Relational schema tables", "InnoDB foreign keys restrict integrity", "Indexes lookup optimization"], header_bg=(241, 245, 249))
    
    # Connections
    draw_orthogonal_arrow(draw, [(800, 240), (800, 360)], "Asynchronous API JSON Queries")
    draw_orthogonal_arrow(draw, [(800, 520), (800, 680)], "Raw Parameterized Queries")
    
    img.save(f"{output_dir}/diagram_module_hierarchy.png")

# ---------------------------------------------------------
# 7. CLASS DIAGRAM
# ---------------------------------------------------------
def make_class_diagram():
    img = Image.new("RGB", (1600, 1000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 1600, 60], fill=COLOR_PRIMARY)
    draw.text((30, 18), "Class diagram", fill=COLOR_WHITE, font=font_title)
    
    # Class: User
    draw_premium_box(draw, 100, 100, 350, 290, "User", [
        "+ id : int [PK]",
        "+ first_name : str",
        "+ email : str [UNI]",
        "+ role : str",
        "+ avatar_path : str",
        "---",
        "+ register() : bool",
        "+ authenticate() : bool"
    ], header_bg=(243, 232, 255))
    
    # Class: Project
    draw_premium_box(draw, 500, 100, 750, 320, "Project", [
        "+ id : str [PK]",
        "+ client_id : int [FK]",
        "+ designer_id : int [FK]",
        "+ name : str",
        "+ budget : decimal",
        "+ progress : int",
        "+ status : str",
        "---",
        "+ create() : bool",
        "+ update_progress() : int",
        "+ get_financials() : dict"
    ], header_bg=(243, 232, 255))
    
    # Class: Payment
    draw_premium_box(draw, 900, 100, 1150, 270, "Payment", [
        "+ id : int [PK]",
        "+ project_id : str [FK]",
        "+ amount : decimal",
        "+ payment_method : str",
        "---",
        "+ record() : bool",
        "+ get_receipt() : dict"
    ], header_bg=(243, 232, 255))
    
    # Class: Inquiry
    draw_premium_box(draw, 100, 500, 350, 700, "Inquiry", [
        "+ id : str [PK]",
        "+ client_id : int [FK]",
        "+ designer_id : int [FK]",
        "+ budget : str",
        "+ status : str",
        "---",
        "+ submit() : bool",
        "+ approve() : bool"
    ], header_bg=(243, 232, 255))
    
    # Class: Inventory
    draw_premium_box(draw, 500, 500, 750, 690, "Inventory", [
        "+ id : int [PK]",
        "+ designer_id : int [FK]",
        "+ item_name : str",
        "+ quantity : int",
        "+ unit_price : decimal",
        "---",
        "+ adjust_stock() : int",
        "+ check_availability() : bool"
    ], header_bg=(243, 232, 255))
    
    # Class: Message
    draw_premium_box(draw, 900, 500, 1150, 670, "Message", [
        "+ id : int [PK]",
        "+ sender_id : int [FK]",
        "+ project_id : str",
        "+ text : str",
        "---",
        "+ send() : bool",
        "+ mark_as_read() : bool"
    ], header_bg=(243, 232, 255))
    
    # Connections
    draw_orthogonal_arrow(draw, [(350, 160), (500, 160)], "1..* pair")
    draw_orthogonal_arrow(draw, [(750, 160), (900, 160)], "1..* pays")
    draw_orthogonal_arrow(draw, [(225, 290), (225, 500)], "1..* requests")
    draw_orthogonal_arrow(draw, [(625, 320), (625, 500)], "1..* audits")
    draw_orthogonal_arrow(draw, [(750, 290), (820, 290), (820, 585), (900, 585)], "1..* writes")
    
    img.save(f"{output_dir}/diagram_class.png")

if __name__ == "__main__":
    make_erd()
    make_use_case()
    make_activity()
    make_sequence()
    make_deployment()
    make_module_hierarchy()
    make_class_diagram()
    print("All 7 super high quality architectural diagrams successfully drawn!")
