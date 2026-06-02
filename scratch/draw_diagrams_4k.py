import os
from PIL import Image, ImageDraw, ImageFont

# Set up dedicated target folder
output_dir = "project_documentation_diagrams"
os.makedirs(output_dir, exist_ok=True)

# Load doubled font sizes for ultra high-resolution rendering
try:
    font_title = ImageFont.truetype("arial.ttf", 44)
    font_subtitle = ImageFont.truetype("arial.ttf", 26)
    font_bold = ImageFont.truetype("arial.ttf", 21)
    font_regular = ImageFont.truetype("arial.ttf", 19)
    font_small = ImageFont.truetype("arial.ttf", 17)
except IOError:
    # Fallback to default if Arial not found
    font_title = ImageFont.load_default()
    font_subtitle = ImageFont.load_default()
    font_bold = ImageFont.load_default()
    font_regular = ImageFont.load_default()
    font_small = ImageFont.load_default()

# ---------------------------------------------------------
# 4K COLOR SHEME CONFIGURATION (Slate Blueprint Style)
# ---------------------------------------------------------
COLOR_PRIMARY = (15, 23, 42)       # Slate 900
COLOR_TEXT = (51, 65, 85)         # Slate 700
COLOR_BORDER = (203, 213, 225)     # Slate 300
COLOR_ACCENT = (2, 132, 199)       # Sky 600
COLOR_BG_LIGHT = (248, 250, 252)   # Slate 50
COLOR_WHITE = (255, 255, 255)

def draw_premium_box_4k(draw, x1, y1, x2, y2, title, fields=[], bg_color=(255, 255, 255), border_color=COLOR_PRIMARY, header_bg=COLOR_PRIMARY):
    """Draws a premium 4K UML card with doubled line borders and paddings."""
    # Doubled shadow offset
    draw.rectangle([x1 + 8, y1 + 8, x2 + 8, y2 + 8], fill=(226, 232, 240))
    # Main card borders
    draw.rectangle([x1, y1, x2, y2], fill=bg_color, outline=border_color, width=3)
    
    # Header fill (50px high instead of 25px)
    draw.rectangle([x1, y1, x2, y1 + 50], fill=header_bg)
    
    # Header title
    title_w = draw.textlength(title, font=font_bold)
    text_color = COLOR_WHITE if header_bg == COLOR_PRIMARY else COLOR_PRIMARY
    draw.text((x1 + (x2 - x1 - title_w)/2, y1 + 12), title, fill=text_color, font=font_bold)
    
    # Render fields with exact double spacing
    curr_y = y1 + 64
    for idx, f in enumerate(fields):
        if "---" in f:
            draw.line([x1, curr_y + 8, x2, curr_y + 8], fill=COLOR_BORDER, width=2)
            curr_y += 20
            continue
            
        txt_color = COLOR_PRIMARY if ("[PK]" in f or "[FK]" in f) else COLOR_TEXT
        draw.text((x1 + 20, curr_y), f, fill=txt_color, font=font_regular)
        curr_y += 30

def draw_orthogonal_arrow_4k(draw, points, label="", dashed=False, color=COLOR_ACCENT):
    """Draws multi-segmented orthogonal lines (elbows) with sharp arrowheads in 4K resolution."""
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i+1]
        if dashed:
            dx, dy = x2 - x1, y2 - y1
            length = (dx*dx + dy*dy) ** 0.5
            if length > 0:
                ux, uy = dx/length, dy/length
                dash_len = 12
                curr_len = 0
                while curr_len < length:
                    sx = x1 + ux * curr_len
                    sy = y1 + uy * curr_len
                    ex = x1 + ux * min(curr_len + dash_len, length)
                    ey = y1 + uy * min(curr_len + dash_len, length)
                    draw.line([sx, sy, ex, ey], fill=color, width=4)
                    curr_len += dash_len * 2
        else:
            draw.line([x1, y1, x2, y2], fill=color, width=4)
            
    # Arrowhead at final segment (doubled arrowhead dimensions)
    xf, yf = points[-1]
    xp, yp = points[-2]
    dx, dy = xf - xp, yf - yp
    length = (dx*dx + dy*dy) ** 0.5
    if length > 0:
        ux, uy = dx/length, dy/length
        al = 16
        lx = xf - ux * al + uy * (al/2)
        ly = yf - uy * al - ux * (al/2)
        rx = xf - ux * al - uy * (al/2)
        ry = yf - uy * al + ux * (al/2)
        draw.line([xf, yf, lx, ly], fill=color, width=4)
        draw.line([xf, yf, rx, ry], fill=color, width=4)
        
    # Label along first segment
    if label:
        lx = (points[0][0] + points[1][0])/2
        ly = (points[0][1] + points[1][1])/2
        txt_w = draw.textlength(label, font=font_small)
        # Shield background
        draw.rectangle([lx - txt_w/2 - 8, ly - 28, lx + txt_w/2 + 8, ly + 4], fill=COLOR_WHITE, outline=COLOR_BORDER, width=2)
        draw.text((lx - txt_w/2, ly - 20), label, fill=COLOR_PRIMARY, font=font_small)

def draw_premium_actor_4k(draw, cx, cy, name):
    """Draws an actor stick-figure icon in 4K resolution."""
    draw.ellipse([cx - 16, cy - 64, cx + 16, cy - 32], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=4)
    draw.line([cx, cy - 32, cx, cy + 20], fill=COLOR_PRIMARY, width=4)
    draw.line([cx - 28, cy - 16, cx + 28, cy - 16], fill=COLOR_PRIMARY, width=4)
    draw.line([cx, cy + 20, cx - 20, cy + 56], fill=COLOR_PRIMARY, width=4)
    draw.line([cx, cy + 20, cx + 20, cy + 56], fill=COLOR_PRIMARY, width=4)
    
    txt_w = draw.textlength(name, font=font_bold)
    draw.rectangle([cx - txt_w/2 - 12, cy + 68, cx + txt_w/2 + 12, cy + 100], fill=(241, 245, 249), outline=COLOR_BORDER, width=2)
    draw.text((cx - txt_w/2, cy + 72), name, fill=COLOR_PRIMARY, font=font_bold)

def draw_premium_ellipse_4k(draw, cx, cy, rx, ry, text, bg_color=(224, 242, 254), border_color=COLOR_ACCENT):
    """Draws a premium rounded ellipse in 4K resolution."""
    draw.ellipse([cx - rx + 4, cy - ry + 4, cx + rx + 4, cy + ry + 4], fill=(226, 232, 240))
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=bg_color, outline=border_color, width=2)
    txt_w = draw.textlength(text, font=font_bold)
    draw.text((cx - txt_w/2, cy - 12), text, fill=COLOR_PRIMARY, font=font_bold)

def draw_premium_diamond_4k(draw, cx, cy, rx, ry, text):
    """Draws decision diamond in 4K resolution."""
    points = [
        (cx, cy - ry),
        (cx + rx, cy),
        (cx, cy + ry),
        (cx - rx, cy)
    ]
    draw.polygon(points, fill=(254, 243, 199), outline=COLOR_PRIMARY, width=2)
    txt_w = draw.textlength(text, font=font_bold)
    draw.text((cx - txt_w/2, cy - 12), text, fill=COLOR_PRIMARY, font=font_bold)

# ---------------------------------------------------------
# 1. ENTITY RELATIONSHIP DIAGRAM (4K)
# ---------------------------------------------------------
def make_erd():
    img = Image.new("RGB", (3200, 2000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    # Title Block
    draw.rectangle([0, 0, 3200, 120], fill=COLOR_PRIMARY)
    draw.text((60, 36), "Entity Relationship Diagram", fill=COLOR_WHITE, font=font_title)
    
    # Table positions (exactly doubled)
    draw_premium_box_4k(draw, 1000, 200, 1480, 600, "users", [
        "id : INT [PK]",
        "first_name : VARCHAR(50)",
        "last_name : VARCHAR(50)",
        "email : VARCHAR(100) [UNI]",
        "phone : VARCHAR(20)",
        "role : ENUM",
        "avatar_path : VARCHAR(255)"
    ])
    
    draw_premium_box_4k(draw, 200, 200, 680, 600, "inquiries", [
        "id : VARCHAR(50) [PK]",
        "client_id : INT [FK]",
        "designer_id : INT [FK]",
        "name : VARCHAR(100)",
        "type : VARCHAR(100)",
        "budget : VARCHAR(50)",
        "status : VARCHAR(50)"
    ])
    
    draw_premium_box_4k(draw, 1800, 200, 2280, 560, "inventory", [
        "id : INT [PK]",
        "designer_id : INT [FK]",
        "item_name : VARCHAR(100)",
        "quantity : INT",
        "unit_price : DECIMAL(15,2)",
        "project_id : VARCHAR(50) [FK]"
    ])
    
    # Row 2
    draw_premium_box_4k(draw, 200, 800, 680, 1160, "messages", [
        "id : INT [PK]",
        "sender_id : INT [FK]",
        "project_id : VARCHAR(50) [FK]",
        "text : TEXT",
        "created_at : TIMESTAMP",
        "is_read : TINYINT(1)"
    ])
    
    draw_premium_box_4k(draw, 1000, 800, 1480, 1240, "projects", [
        "id : VARCHAR(50) [PK]",
        "client_id : INT [FK]",
        "designer_id : INT [FK]",
        "name : VARCHAR(255)",
        "budget : DECIMAL(15,2)",
        "progress : INT",
        "status : VARCHAR(50)"
    ])
    
    draw_premium_box_4k(draw, 1800, 800, 2280, 1120, "milestones", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "title : VARCHAR(255)",
        "is_completed : TINYINT(1)"
    ])
    
    # Row 3
    draw_premium_box_4k(draw, 200, 1400, 680, 1720, "project_expenses", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "category : ENUM",
        "amount : DECIMAL(15,2)",
        "inventory_item_id : INT [FK]"
    ])
    
    draw_premium_box_4k(draw, 1000, 1400, 1480, 1700, "payments", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "amount : DECIMAL(15,2)",
        "payment_method : VARCHAR(50)"
    ])
    
    draw_premium_box_4k(draw, 1800, 1400, 2280, 1720, "files", [
        "id : INT [PK]",
        "project_id : VARCHAR(50) [FK]",
        "uploader_id : INT [FK]",
        "filename : VARCHAR(255)",
        "filepath : VARCHAR(255)"
    ])
    
    # Relationships with 4K Orthogonal segment lines
    draw_orthogonal_arrow_4k(draw, [(1000, 300), (680, 300)], "users.id -> client_id")
    draw_orthogonal_arrow_4k(draw, [(1240, 600), (1240, 800)], "users.id -> client_id")
    draw_orthogonal_arrow_4k(draw, [(1480, 300), (1800, 300)], "users.id -> designer_id")
    draw_orthogonal_arrow_4k(draw, [(1000, 500), (840, 500), (840, 900), (680, 900)], "users.id -> sender_id")
    draw_orthogonal_arrow_4k(draw, [(1480, 500), (1640, 500), (1640, 1500), (1800, 1500)], "users.id -> uploader_id")
    draw_orthogonal_arrow_4k(draw, [(1480, 900), (1800, 900)], "projects.id -> project_id")
    draw_orthogonal_arrow_4k(draw, [(1480, 1100), (1640, 1100), (1640, 1320), (2040, 1320), (2040, 1400)], "projects.id -> project_id")
    draw_orthogonal_arrow_4k(draw, [(1240, 1240), (1240, 1400)], "projects.id -> project_id")
    draw_orthogonal_arrow_4k(draw, [(1000, 1100), (840, 1100), (840, 1500), (680, 1500)], "projects.id -> project_id")
    draw_orthogonal_arrow_4k(draw, [(2040, 560), (2040, 680), (2400, 680), (2400, 1840), (440, 1840), (440, 1720)], "inventory.id -> item_id")
    
    img.save(f"{output_dir}/diagram_erd.png")

# ---------------------------------------------------------
# 2. USE CASE DIAGRAM (4K)
# ---------------------------------------------------------
def make_use_case():
    img = Image.new("RGB", (3200, 2000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 3200, 120], fill=COLOR_PRIMARY)
    draw.text((60, 36), "Use case Diagram", fill=COLOR_WHITE, font=font_title)
    
    draw.rectangle([706, 186, 2506, 1866], fill=(226, 232, 240))
    draw.rectangle([700, 180, 2500, 1860], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=3)
    draw.text((740, 220), "System Boundary: DesignDesk Web Platform", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw_premium_actor_4k(draw, 320, 900, "Client Partner")
    draw_premium_actor_4k(draw, 2880, 900, "Studio Designer (Admin)")
    
    use_cases = [
        ("UC-1: Access Client Dashboard", 1600, 360),
        ("UC-2: Submit Visual Design Inquiries", 1600, 560),
        ("UC-3: Track Real-Time Milestones", 1600, 760),
        ("UC-4: Upload & Fetch Blueprint Files", 1600, 960),
        ("UC-5: Chat in Collaboration Workspace", 1600, 1160),
        ("UC-6: Record billing & receipts", 1600, 1360),
        ("UC-7: Adjust material stock cards", 1600, 1560),
        ("UC-8: Review Financial profit analytics", 1600, 1760)
    ]
    
    for text, cx, cy in use_cases:
        draw_premium_ellipse_4k(draw, cx, cy, 420, 60, text)
        
    for cy in [360, 560, 760, 960, 1160]:
        draw.line([400, 900, 1180, cy], fill=COLOR_PRIMARY, width=2)
        
    for cy in [360, 760, 960, 1160, 1360, 1560, 1760]:
        draw.line([2800, 900, 2020, cy], fill=COLOR_PRIMARY, width=2)
        
    img.save(f"{output_dir}/diagram_use_case.png")

# ---------------------------------------------------------
# 3. ACTIVITY DIAGRAM (4K)
# ---------------------------------------------------------
def make_activity():
    img = Image.new("RGB", (3200, 2000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 3200, 120], fill=COLOR_PRIMARY)
    draw.text((60, 36), "Activity Diagram", fill=COLOR_WHITE, font=font_title)
    
    draw.ellipse([1600 - 20, 200 - 20, 1600 + 20, 200 + 20], fill=COLOR_ACCENT)
    draw_orthogonal_arrow_4k(draw, [(1600, 220), (1600, 320)])
    
    draw_premium_ellipse_4k(draw, 1600, 380, 260, 60, "Submit Design Inquiry", bg_color=(241, 245, 249))
    draw_orthogonal_arrow_4k(draw, [(1600, 440), (1600, 540)])
    
    draw_premium_diamond_4k(draw, 1600, 660, 200, 120, "Evaluate Inquiry")
    
    draw_orthogonal_arrow_4k(draw, [(1600, 780), (1600, 960)], "Approved")
    draw_orthogonal_arrow_4k(draw, [(1800, 660), (2300, 660)], "Declined")
    
    draw_premium_ellipse_4k(draw, 2540, 660, 240, 60, "Archive Prospect Ticket", bg_color=(241, 245, 249))
    
    draw_premium_ellipse_4k(draw, 1600, 1020, 260, 60, "Deploy Project Workspace", bg_color=(241, 245, 249))
    draw_orthogonal_arrow_4k(draw, [(1600, 1080), (1600, 1180)])
    
    draw_premium_ellipse_4k(draw, 1600, 1240, 260, 60, "Assign Designer & Client", bg_color=(241, 245, 249))
    draw_orthogonal_arrow_4k(draw, [(1600, 1300), (1600, 1400)])
    
    draw_premium_ellipse_4k(draw, 1600, 1460, 300, 60, "Milestone Tracking & Invoicing", bg_color=(241, 245, 249))
    draw_orthogonal_arrow_4k(draw, [(1600, 1520), (1600, 1620)])
    
    draw_premium_ellipse_4k(draw, 1600, 1680, 260, 60, "Project Complete & Audit", bg_color=(241, 245, 249))
    draw_orthogonal_arrow_4k(draw, [(1600, 1740), (1600, 1840)])
    
    draw.ellipse([1600 - 30, 1870 - 30, 1600 + 30, 1870 + 30], outline=COLOR_PRIMARY, width=4)
    draw.ellipse([1600 - 18, 1870 - 18, 1600 + 18, 1870 + 18], fill=COLOR_PRIMARY)
    
    draw_orthogonal_arrow_4k(draw, [(2540, 720), (2540, 1870), (1630, 1870)])
    
    img.save(f"{output_dir}/diagram_activity.png")

# ---------------------------------------------------------
# 4. SEQUENCE DIAGRAM (4K)
# ---------------------------------------------------------
def make_sequence():
    img = Image.new("RGB", (3200, 2000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 3200, 120], fill=COLOR_PRIMARY)
    draw.text((60, 36), "Sequence Diagram", fill=COLOR_WHITE, font=font_title)
    
    # Object Boxes
    draw.rectangle([200, 200, 520, 300], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=2)
    draw.text((260, 240), "Client User", fill=COLOR_PRIMARY, font=font_bold)
    
    draw.rectangle([1000, 200, 1320, 300], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=2)
    draw.text((1030, 240), "Client View (HTML)", fill=COLOR_PRIMARY, font=font_bold)
    
    draw.rectangle([1800, 200, 2160, 300], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=2)
    draw.text((1830, 240), "Flask REST Backend", fill=COLOR_PRIMARY, font=font_bold)
    
    draw.rectangle([2600, 200, 2960, 300], fill=COLOR_BG_LIGHT, outline=COLOR_PRIMARY, width=2)
    draw.text((2640, 240), "MySQL Database", fill=COLOR_PRIMARY, font=font_bold)
    
    # Lifelines
    draw_orthogonal_arrow_4k(draw, [(360, 300), (360, 1800)], dashed=True, color=COLOR_BORDER)
    draw_orthogonal_arrow_4k(draw, [(1160, 300), (1160, 1800)], dashed=True, color=COLOR_BORDER)
    draw_orthogonal_arrow_4k(draw, [(1980, 300), (1980, 1800)], dashed=True, color=COLOR_BORDER)
    draw_orthogonal_arrow_4k(draw, [(2780, 300), (2780, 1800)], dashed=True, color=COLOR_BORDER)
    
    # Activation boxes
    draw.rectangle([354, 400, 366, 1520], fill=COLOR_PRIMARY)
    draw.rectangle([1154, 400, 1166, 1520], fill=COLOR_PRIMARY)
    draw.rectangle([1974, 600, 1986, 1280], fill=COLOR_PRIMARY)
    draw.rectangle([2774, 800, 2786, 1040], fill=COLOR_PRIMARY)
    
    # Messages (exact orthogonal segments)
    draw_orthogonal_arrow_4k(draw, [(366, 400), (1154, 400)], "1. Click View Project Workspace")
    draw_orthogonal_arrow_4k(draw, [(1166, 600), (1974, 600)], "2. GET /api/projects/<pid>")
    draw_orthogonal_arrow_4k(draw, [(1986, 800), (2774, 800)], "3. SELECT * FROM projects WHERE id = pid")
    draw_orthogonal_arrow_4k(draw, [(2774, 1040), (1986, 1040)], "4. Return database row values", dashed=True)
    draw_orthogonal_arrow_4k(draw, [(1974, 1280), (1166, 1280)], "5. Response payload (JSON)", dashed=True)
    draw_orthogonal_arrow_4k(draw, [(1166, 1520), (366, 1520)], "6. Render UI cards dynamically", dashed=True)
    
    img.save(f"{output_dir}/diagram_sequence.png")

# ---------------------------------------------------------
# 5. DEPLOYMENT DIAGRAM (4K)
# ---------------------------------------------------------
def make_deployment():
    img = Image.new("RGB", (3200, 2000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 3200, 120], fill=COLOR_PRIMARY)
    draw.text((60, 36), "Deployment Diagram", fill=COLOR_WHITE, font=font_title)
    
    # 3D Node Client
    draw.rectangle([200, 400, 900, 1500], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=4)
    draw.polygon([(200, 400), (240, 360), (940, 360), (900, 400)], fill=(241, 245, 249), outline=COLOR_PRIMARY, width=2)
    draw.polygon([(900, 400), (940, 360), (940, 1460), (900, 1500)], fill=(226, 232, 240), outline=COLOR_PRIMARY, width=2)
    draw.text((240, 440), "<<Device Node>>", fill=COLOR_ACCENT, font=font_bold)
    draw.text((240, 480), "Client User PC/Tablet", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw.rectangle([260, 640, 840, 1040], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=2)
    draw.text((300, 680), "<<Execution Component>>", fill=COLOR_TEXT, font=font_small)
    draw.text((300, 730), "Modern Web Browser", fill=COLOR_PRIMARY, font=font_bold)
    draw.text((300, 800), "- DOM Layout Controller (HTML/CSS)", fill=COLOR_TEXT, font=font_regular)
    draw.text((300, 850), "- Vanilla Javascript Client Module", fill=COLOR_TEXT, font=font_regular)
    
    # 3D Node Server
    draw.rectangle([1200, 400, 1900, 1500], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=4)
    draw.polygon([(1200, 400), (1240, 360), (1940, 360), (1900, 400)], fill=(241, 245, 249), outline=COLOR_PRIMARY, width=2)
    draw.polygon([(1900, 400), (1940, 360), (1940, 1460), (1900, 1500)], fill=(226, 232, 240), outline=COLOR_PRIMARY, width=2)
    draw.text((1240, 440), "<<Execution Server>>", fill=COLOR_ACCENT, font=font_bold)
    draw.text((1240, 480), "Flask REST API Gateway Host", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw.rectangle([1260, 640, 1840, 1040], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=2)
    draw.text((1300, 680), "<<Web Application Component>>", fill=COLOR_TEXT, font=font_small)
    draw.text((1300, 730), "Flask Backend Server engine", fill=COLOR_PRIMARY, font=font_bold)
    draw.text((1300, 800), "- Python 3.10 Runtime environment", fill=COLOR_TEXT, font=font_regular)
    draw.text((1300, 850), "- API endpoint routes (app.py)", fill=COLOR_TEXT, font=font_regular)
    
    # 3D Node DB
    draw.rectangle([2200, 400, 2900, 1500], fill=COLOR_WHITE, outline=COLOR_PRIMARY, width=4)
    draw.polygon([(2200, 400), (2240, 360), (2940, 360), (2900, 400)], fill=(241, 245, 249), outline=COLOR_PRIMARY, width=2)
    draw.polygon([(2900, 400), (2940, 360), (2940, 1460), (2900, 1500)], fill=(226, 232, 240), outline=COLOR_PRIMARY, width=2)
    draw.text((2240, 440), "<<DBMS Host Server>>", fill=COLOR_ACCENT, font=font_bold)
    draw.text((2240, 480), "MySQL Database Host", fill=COLOR_PRIMARY, font=font_subtitle)
    
    draw.rectangle([2260, 640, 2840, 1040], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=2)
    draw.text((2300, 680), "<<Relational System Schema>>", fill=COLOR_TEXT, font=font_small)
    draw.text((2300, 730), "db_workbench_app Schema", fill=COLOR_PRIMARY, font=font_bold)
    draw.text((2300, 800), "- InnoDB Transaction engine", fill=COLOR_TEXT, font=font_regular)
    draw.text((2300, 850), "- 9 persistent tables grid", fill=COLOR_TEXT, font=font_regular)
    
    # Protocols and connections
    draw_orthogonal_arrow_4k(draw, [(900, 800), (1200, 800)], "HTTP / HTTPS (JSON REST API)")
    draw_orthogonal_arrow_4k(draw, [(1900, 800), (2200, 800)], "SQL Connect (TCP Port 3306)")
    
    img.save(f"{output_dir}/diagram_deployment.png")

# ---------------------------------------------------------
# 6. MODULE HIERARCHY DIAGRAM (4K)
# ---------------------------------------------------------
def make_module_hierarchy():
    img = Image.new("RGB", (3200, 2000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 3200, 120], fill=COLOR_PRIMARY)
    draw.text((60, 36), "Module Hierarchy Diagram", fill=COLOR_WHITE, font=font_title)
    
    # Layer 1
    draw.rectangle([100, 160, 3100, 480], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=2)
    draw.text((140, 200), "CLIENT VIEW LAYER (Frontend Client Interfaces)", fill=COLOR_ACCENT, font=font_bold)
    
    draw_premium_box_4k(draw, 200, 260, 560, 440, "clients.html", ["Client Profile grid", "Project assigner cards"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 680, 260, 1040, 440, "projects.html", ["Milestone Gantt trackers", "Architectural measurements"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 1160, 260, 1520, 440, "messages.html", ["Designer-client messages", "Visual asset attachments"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 1640, 260, 2000, 440, "inventory.html", ["Material stock forms", "Unit pricing catalog"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 2120, 260, 2480, 440, "inquiries.html", ["Visual client pitch decks", "Status approval selectors"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 2600, 260, 2960, 440, "index.html", ["Visual designer metrics", "Sales margin reports"], header_bg=(241, 245, 249))
    
    # Layer 2
    draw.rectangle([100, 720, 3100, 1040], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=2)
    draw.text((140, 760), "REST CONTROLLERS & ENDPOINTS (Flask API Gateway - app.py)", fill=COLOR_ACCENT, font=font_bold)
    
    draw_premium_box_4k(draw, 400, 820, 900, 1000, "Auth & Security Service", ["/api/login, /api/register", "Session cookie state validation"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 1000, 820, 1500, 1000, "Workspace Controller", ["/api/projects, /api/milestones", "Interactive blueprint blueprints"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 1600, 820, 2100, 1000, "Financial Billing Controller", ["/api/payments, /api/expenses", "Zebra report ledger sheets"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 2200, 820, 2700, 1000, "Inventory Resource Controller", ["/api/inventory", "Stock catalog adjustment endpoints"], header_bg=(241, 245, 249))
    
    # Layer 3
    draw.rectangle([100, 1360, 3100, 1680], fill=COLOR_BG_LIGHT, outline=COLOR_BORDER, width=2)
    draw.text((140, 1400), "DATA ACCESS LAYER (Relational Database Persistent Engine)", fill=COLOR_ACCENT, font=font_bold)
    
    draw_premium_box_4k(draw, 700, 1460, 1300, 1640, "PyMySQL Connector Service", ["SQL connection driver", "Database cursor query dispatcher", "Hashed credential checker"], header_bg=(241, 245, 249))
    draw_premium_box_4k(draw, 1800, 1460, 2400, 1640, "MySQL 8.0 Engine (db_workbench_app)", ["9 Relational schema tables", "InnoDB foreign keys restrict integrity", "Indexes lookup optimization"], header_bg=(241, 245, 249))
    
    # Connections
    draw_orthogonal_arrow_4k(draw, [(1600, 480), (1600, 720)], "Asynchronous API JSON Queries")
    draw_orthogonal_arrow_4k(draw, [(1600, 1040), (1600, 1360)], "Raw Parameterized Queries")
    
    img.save(f"{output_dir}/diagram_module_hierarchy.png")

# ---------------------------------------------------------
# 7. CLASS DIAGRAM (4K)
# ---------------------------------------------------------
def make_class_diagram():
    img = Image.new("RGB", (3200, 2000), COLOR_WHITE)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([0, 0, 3200, 120], fill=COLOR_PRIMARY)
    draw.text((60, 36), "Class diagram", fill=COLOR_WHITE, font=font_title)
    
    # Class: User (exactly doubled)
    draw_premium_box_4k(draw, 200, 200, 700, 580, "User", [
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
    draw_premium_box_4k(draw, 1000, 200, 1500, 640, "Project", [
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
    draw_premium_box_4k(draw, 1800, 200, 2300, 540, "Payment", [
        "+ id : int [PK]",
        "+ project_id : str [FK]",
        "+ amount : decimal",
        "+ payment_method : str",
        "---",
        "+ record() : bool",
        "+ get_receipt() : dict"
    ], header_bg=(243, 232, 255))
    
    # Class: Inquiry
    draw_premium_box_4k(draw, 200, 1000, 700, 1400, "Inquiry", [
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
    draw_premium_box_4k(draw, 1000, 1000, 1500, 1380, "Inventory", [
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
    draw_premium_box_4k(draw, 1800, 1000, 2300, 1340, "Message", [
        "+ id : int [PK]",
        "+ sender_id : int [FK]",
        "+ project_id : str",
        "+ text : str",
        "---",
        "+ send() : bool",
        "+ mark_as_read() : bool"
    ], header_bg=(243, 232, 255))
    
    # Connections
    draw_orthogonal_arrow_4k(draw, [(700, 320), (1000, 320)], "1..* pair")
    draw_orthogonal_arrow_4k(draw, [(1500, 320), (1800, 320)], "1..* pays")
    draw_orthogonal_arrow_4k(draw, [(450, 580), (450, 1000)], "1..* requests")
    draw_orthogonal_arrow_4k(draw, [(1250, 640), (1250, 1000)], "1..* audits")
    draw_orthogonal_arrow_4k(draw, [(1500, 580), (1640, 580), (1640, 1170), (1800, 1170)], "1..* writes")
    
    img.save(f"{output_dir}/diagram_class.png")

if __name__ == "__main__":
    make_erd()
    make_use_case()
    make_activity()
    make_sequence()
    make_deployment()
    make_module_hierarchy()
    make_class_diagram()
    print("All 7 ultra-high-resolution 4K diagrams successfully drawn!")
