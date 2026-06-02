import json
import datetime
import re
from fpdf import FPDF

# Custom PDF class with elegant minimalist Header & Footer
class DB_Schema_PDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font('Helvetica', 'B', 8)
            self.set_text_color(0, 0, 0) # Minimalist Black
            self.cell(100, 8, 'DESIGNDESK APP - DATABASE SCHEMA SPECIFICATION', 0, 0, 'L')
            self.set_font('Helvetica', 'I', 8)
            self.set_text_color(100, 116, 139) # Slate 500
            self.cell(90, 8, f'Page {self.page_no()}', 0, 0, 'R')
            self.ln(8)
            
            # Pure black separator line
            self.set_draw_color(0, 0, 0)
            self.set_line_width(0.5)
            self.line(10, 18, 200, 18)
            self.ln(4)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font('Helvetica', 'I', 8)
            self.set_text_color(100, 116, 139)
            self.cell(0, 10, 'CONFIDENTIAL - FOR SYSTEM DEVELOPMENT AND AUDITING PURPOSES ONLY', 0, 0, 'C')

def parse_type(db_type):
    """
    Parses a MySQL data type (e.g. VARCHAR(255) or DECIMAL(15,2)) 
    into base type and field size matching the user's template.
    """
    db_type = db_type.upper()
    match = re.match(r'^([A-Z]+)\((.+)\)', db_type)
    if match:
        base = match.group(1)
        size_content = match.group(2)
        if base == "ENUM":
            return "ENUM", "-"
        else:
            return base, size_content.replace("'", "")
    else:
        if db_type == "INT":
            return "INT", "11"
        return db_type, "-"

def draw_row(pdf, widths, data, headers=False, is_main_table=True):
    """
    Renders a table row using the exact layout from the reference image:
    Clean black borders, bold black headers, white fills, and perfect text wrapping.
    """
    line_height = 4.0
    padding = 2.5
    
    # Calculate cell line counts
    num_lines = []
    for idx, text in enumerate(data):
        t_str = str(text) if text is not None else "-"
        lines = pdf.multi_cell(widths[idx] - 4, line_height, t_str, split_only=True)
        num_lines.append(max(1, len(lines)))
        
    max_lines = max(num_lines)
    row_height = max_lines * line_height + padding * 2
    
    # Page break check
    if pdf.get_y() + row_height > 275:
        pdf.add_page()
        if is_main_table and not headers:
            # Redraw Table Header Row
            pdf.set_fill_color(255, 255, 255) # Pure White
            pdf.set_draw_color(0, 0, 0) # Pure Black lines
            pdf.set_text_color(0, 0, 0) # Black text
            pdf.set_font('Helvetica', 'B', 9)
            
            header_titles = ["Field Name", "Field Type", "Field Size", "Constraints", "Description"]
            hx = pdf.get_x()
            hy = pdf.get_y()
            for idx, h in enumerate(header_titles):
                cell_x = hx + sum(widths[:idx])
                pdf.rect(cell_x, hy, widths[idx], 8, 'DF')
                pdf.set_xy(cell_x + 2, hy + 2)
                pdf.cell(widths[idx] - 4, 4, h, 0, 0, 'L')
            pdf.set_xy(hx, hy + 8)
            
    start_x = pdf.get_x()
    start_y = pdf.get_y()
    
    # 1. Draw backgrounds and borders (Classic black and white minimalist grid)
    pdf.set_fill_color(255, 255, 255) # Pure White
    pdf.set_draw_color(0, 0, 0) # Black outline
    pdf.set_line_width(0.4)
    
    for idx, text in enumerate(data):
        cell_x = start_x + sum(widths[:idx])
        pdf.rect(cell_x, start_y, widths[idx], row_height, 'DF')
            
    # 2. Draw text
    pdf.set_text_color(0, 0, 0) # Black text
    for idx, text in enumerate(data):
        cell_x = start_x + sum(widths[:idx])
        pdf.set_xy(cell_x + 2, start_y + padding)
        
        if headers:
            pdf.set_font('Helvetica', 'B', 9)
        else:
            if idx == 0:
                pdf.set_font('Helvetica', 'B', 8.5) # Bold field names matching template
            else:
                pdf.set_font('Helvetica', '', 8)
                
        t_str = str(text) if text is not None else "-"
        pdf.multi_cell(widths[idx] - 4, line_height, t_str, border=0, align='L')
        
    pdf.set_xy(start_x, start_y + row_height)

# High-fidelity short field-by-field explanations matching the template style
COLUMN_DESCRIPTIONS = {
    # users
    "users.id": "User ID",
    "users.first_name": "First name",
    "users.last_name": "Last name",
    "users.email": "Email address",
    "users.phone": "Phone number",
    "users.password_hash": "Password hash",
    "users.role": "User role",
    "users.created_at": "Created date",
    "users.avatar_path": "Avatar file path",
    
    # projects
    "projects.id": "Project ID",
    "projects.client_id": "Client ID",
    "projects.designer_id": "Designer ID",
    "projects.name": "Project name",
    "projects.location": "Project location",
    "projects.budget": "Project budget",
    "projects.progress": "Project progress",
    "projects.status": "Project status",
    "projects.created_at": "Created date",
    "projects.amount_paid": "Amount paid",
    "projects.layout_image_path": "Layout image path",
    "projects.layout_dimensions": "Layout dimensions",
    "projects.layout_status": "Layout status",
    "projects.request_extra_payment": "Extra payment flag",
    
    # inquiries
    "inquiries.id": "Inquiry ID",
    "inquiries.client_id": "Client ID",
    "inquiries.designer_id": "Designer ID",
    "inquiries.name": "Inquiry name",
    "inquiries.type": "Inquiry type",
    "inquiries.location": "Inquiry location",
    "inquiries.budget": "Inquiry budget",
    "inquiries.timeline": "Inquiry timeline",
    "inquiries.vision": "Inquiry vision",
    "inquiries.status": "Inquiry status",
    "inquiries.created_at": "Created date",
    "inquiries.images": "Reference images",
    
    # inventory
    "inventory.id": "Inventory ID",
    "inventory.designer_id": "Designer ID",
    "inventory.item_name": "Item name",
    "inventory.category": "Item category",
    "inventory.quantity": "Item quantity",
    "inventory.unit": "Item unit",
    "inventory.status": "Item status",
    "inventory.created_at": "Created date",
    "inventory.project_id": "Project ID",
    "inventory.unit_price": "Unit price",
    
    # project_expenses
    "project_expenses.id": "Expense ID",
    "project_expenses.project_id": "Project ID",
    "project_expenses.category": "Expense category",
    "project_expenses.description": "Expense description",
    "project_expenses.amount": "Expense amount",
    "project_expenses.created_at": "Created date",
    "project_expenses.inventory_item_id": "Inventory item ID",
    
    # payments
    "payments.id": "Payment ID",
    "payments.project_id": "Project ID",
    "payments.amount": "Payment amount",
    "payments.payment_method": "Payment method",
    "payments.notes": "Payment notes",
    "payments.created_at": "Created date",
    
    # messages
    "messages.id": "Message ID",
    "messages.sender_id": "Sender ID",
    "messages.project_id": "Project ID",
    "messages.text": "Message text",
    "messages.created_at": "Created date",
    "messages.is_read": "Read status flag",
    
    # milestones
    "milestones.id": "Milestone ID",
    "milestones.project_id": "Project ID",
    "milestones.title": "Milestone title",
    "milestones.is_completed": "Completion status flag",
    "milestones.created_at": "Created date",
    
    # files
    "files.id": "File ID",
    "files.project_id": "Project ID",
    "files.uploader_id": "Uploader ID",
    "files.filename": "File name",
    "files.filepath": "File path",
    "files.created_at": "Created date"
}

def generate_pdf():
    with open("scratch/db_schema.json", "r") as f:
        schema = json.load(f)
        
    pdf = DB_Schema_PDF(orientation='P', unit='mm', format='A4')
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    
    # ---------------------------------------------------------
    # COVER PAGE (Premium Minimalist Minimal Black Style)
    # ---------------------------------------------------------
    # Clean black frame border
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(1.0)
    pdf.rect(10, 10, 190, 277, 'D')
    
    # Thin divider lines
    pdf.set_line_width(0.4)
    pdf.line(20, 75, 190, 75)
    
    # Cover Text
    pdf.set_y(40)
    pdf.set_x(20)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(100, 116, 139) # Slate
    pdf.cell(0, 8, 'TECHNICAL SPECIFICATION & DOCUMENTATION', 0, 0, 'L')
    pdf.ln(12)
    
    pdf.set_x(20)
    pdf.set_font('Helvetica', 'B', 24)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 12, 'DESIGNDESK APPLICATION', 0, 0, 'L')
    pdf.ln(10)
    pdf.set_x(20)
    pdf.cell(0, 12, 'DATABASE STRUCTURE', 0, 0, 'L')
    pdf.ln(16)
    
    pdf.set_x(20)
    pdf.set_font('Helvetica', '', 10.5)
    pdf.set_text_color(51, 65, 85)
    pdf.multi_cell(170, 6.0, 'A formal schema reference detailing every table column, relational constraint, and technical metadata binding the db_workbench_app environment.')
    
    # Metadata Block
    pdf.set_y(150)
    pdf.set_x(20)
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 8, 'DOCUMENT CONTROL', 0, 0, 'L')
    pdf.ln(8)
    
    # Control Divider
    pdf.line(20, 159, 190, 159)
    pdf.ln(4)
    
    metadata_fields = [
        ("Application Suite:", "DesignDesk Interior Design Platform"),
        ("Database Engine:", "MySQL 8.0+ (db_workbench_app)"),
        ("Total Tables:", f"{len(schema)} System Tables"),
        ("Generation Date:", datetime.date.today().strftime("%B %d, %Y")),
        ("Security Context:", "Confidential (Internal Team Only)"),
        ("Document Version:", "v1.2.0 (Release Audit)")
    ]
    
    for label, val in metadata_fields:
        pdf.set_x(20)
        pdf.set_font('Helvetica', 'B', 9.5)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(40, 7, label, 0, 0, 'L')
        pdf.set_font('Helvetica', '', 9.5)
        pdf.cell(0, 7, val, 0, 0, 'L')
        pdf.ln(7)
        
    # Cover Footer
    pdf.set_y(260)
    pdf.set_x(20)
    pdf.set_font('Helvetica', 'I', 8)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, 'Designed by Google Deepmind Advanced Agentic Coding - Antigravity', 0, 0, 'C')
    
    # ---------------------------------------------------------
    # INTRODUCTION & ARCHITECTURE OVERVIEW
    # ---------------------------------------------------------
    pdf.add_page()
    
    pdf.set_font('Helvetica', 'B', 16)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, '1. Introduction & Overview', 0, 0, 'L')
    pdf.ln(12)
    
    # Divider line
    pdf.set_line_width(0.5)
    pdf.line(10, 27, 200, 27)
    pdf.ln(4)
    
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(51, 65, 85)
    intro_txt = (
        "The DesignDesk database ecosystem is built on a highly optimized MySQL relational model. "
        "It supports the core administrative processes of the interior design studio, managing "
        "everything from primary client acquisition (leads/inquiries) and project workflows (files, milestones) "
        "to detailed financial control (payments, expenses) and real-time designer-client communications (messages).\n\n"
        "This specification serves as the official schema reference manual, compiled to facilitate smooth backend "
        "audits, future API integrations, and code maintenance. "
        "All table definitions, relations, index key constraints, and default behaviors are detailed herein."
    )
    pdf.multi_cell(0, 5.5, intro_txt)
    pdf.ln(6)
    
    pdf.set_font('Helvetica', 'B', 13)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 8, 'System Table Index', 0, 0, 'L')
    pdf.ln(10)
    
    # Index Table Headers
    idx_widths = [40, 110, 40]
    idx_headers = ["Table Name", "Core Functional Description", "Primary Key Type"]
    draw_row(pdf, idx_widths, idx_headers, headers=True, is_main_table=False)
    
    table_meta = {
        "users": ("User Profiles", "Stores customer accounts & administrator (designer) profiles with hashed credentials.", "INT (Auto-Inc)"),
        "projects": ("Project Directory", "Tracks design projects, coordinates client-designer pairs, status, & financials.", "VARCHAR(50)"),
        "inquiries": ("Lead Sourcing", "Manages initial client consultation requests, budgets, design notes, & assets.", "VARCHAR(50)"),
        "inventory": ("Material Stock", "Maintains studio inventory and decorative items linked to designers.", "INT (Auto-Inc)"),
        "project_expenses": ("Cost Tracking", "Logs precise project expenditures (material, labor, etc.) for margin review.", "INT (Auto-Inc)"),
        "payments": ("Client Ledger", "Records financial billing installments paid by clients for dynamic dashboards.", "INT (Auto-Inc)"),
        "messages": ("Chat System", "Houses real-time collaborative messages between clients and studio designers.", "INT (Auto-Inc)"),
        "milestones": ("Project Phasing", "Tracks phase checkpoints (layout, execution) to auto-calculate progress.", "INT (Auto-Inc)"),
        "files": ("File Workspace", "Manages file references, blueprints, and document uploads for visual client assets.", "INT (Auto-Inc)")
    }
    
    for t_name in sorted(schema.keys()):
        disp_name, desc, pk_type = table_meta.get(t_name, (t_name.capitalize(), "System table.", "Unknown"))
        draw_row(pdf, idx_widths, [t_name, desc, pk_type], headers=False, is_main_table=False)
        
    # ---------------------------------------------------------
    # DATA DICTIONARY / SPECIFICATIONS (User Template Layout)
    # ---------------------------------------------------------
    # Columns: Field Name (38mm) | Field Type (24mm) | Field Size (18mm) | Constraints (35mm) | Description (75mm) = 190mm Total
    widths = [38, 24, 18, 35, 75]
    headers = ["Field Name", "Field Type", "Field Size", "Constraints", "Description"]
    
    for t_name in sorted(schema.keys()):
        pdf.add_page()
        
        # Section Header
        pdf.set_font('Helvetica', 'B', 15)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, f'Table: {t_name}', 0, 0, 'L')
        pdf.ln(10)
        
        # Pure Black divider line
        pdf.set_line_width(0.5)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)
        
        # Description
        pdf.set_font('Helvetica', 'I', 9.5)
        pdf.set_text_color(100, 116, 139)
        disp_name, desc, _ = table_meta.get(t_name, (t_name.capitalize(), "System table details.", ""))
        pdf.multi_cell(0, 5, f"Functional Role: {desc}")
        pdf.ln(3)
        
        # Table Header
        draw_row(pdf, widths, headers, headers=True, is_main_table=True)
        
        # Data Rows
        for col in schema[t_name]['columns']:
            field_name = col['Field']
            
            # 1. Parse type and size
            base_type, size_val = parse_type(col['Type'])
            
            # 2. Map constraints
            constraints_list = []
            
            # Primary Key
            if col['Key'] == "PRI":
                constraints_list.append("PK")
            
            # Foreign Key
            is_fk = False
            for fk in schema[t_name]['foreign_keys']:
                if fk['COLUMN_NAME'] == col['Field']:
                    is_fk = True
                    break
            if is_fk:
                constraints_list.append("FK")
                
            # Unique
            if col['Key'] == "UNI":
                constraints_list.append("UNI")
                
            # Nullability constraints
            if col['Null'] == "YES":
                if not is_fk and col['Key'] != "PRI":
                    constraints_list.append("NULL")
            else:
                if col['Key'] != "PRI":
                    constraints_list.append("NOT NULL")
                    
            # Default
            if col['Default'] is not None:
                df = str(col['Default'])
                if df == "CURRENT_TIMESTAMP":
                    df = "CURRENT_TIME"
                constraints_list.append(f"DEFAULT {df}")
                
            constraints_str = ", ".join(constraints_list) if constraints_list else "-"
            
            # 3. Retrieve description
            desc_key = f"{t_name}.{col['Field']}"
            description = COLUMN_DESCRIPTIONS.get(desc_key, "-")
            
            row_data = [
                field_name,
                base_type,
                size_val,
                constraints_str,
                description
            ]
            draw_row(pdf, widths, row_data, headers=False, is_main_table=True)
            
        pdf.ln(6)
        
        # Foreign Keys Subsection
        fkeys = schema[t_name]['foreign_keys']
        if fkeys:
            if pdf.get_y() + (len(fkeys) * 6 + 10) > 275:
                pdf.add_page()
                
            pdf.set_font('Helvetica', 'B', 10)
            pdf.set_text_color(0, 0, 0)
            pdf.cell(0, 6, "Relational Integrity & Foreign Keys", 0, 0, 'L')
            pdf.ln(7)
            
            pdf.set_font('Helvetica', '', 9)
            pdf.set_text_color(51, 65, 85)
            for fk in fkeys:
                rel_txt = f"- Column [{fk['COLUMN_NAME']}] links to parent table [{fk['REFERENCED_TABLE_NAME']}] on PK [{fk['REFERENCED_COLUMN_NAME']}]."
                pdf.cell(0, 5.5, rel_txt, 0, 0, 'L')
                pdf.ln(5.5)
        else:
            pdf.set_font('Helvetica', 'I', 9)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(0, 6, "Relational Integrity: Self-contained entity (No active foreign keys).", 0, 0, 'L')
            pdf.ln(6)

    # ---------------------------------------------------------
    # RELATIONSHIPS SUMMARY SHEET
    # ---------------------------------------------------------
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, '3. Relational Integrity & Schema Map', 0, 0, 'L')
    pdf.ln(10)
    
    # Pure black divider
    pdf.set_line_width(0.5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(51, 65, 85)
    overview_text = (
        "DesignDesk preserves strict transactional integrity by employing InnoDB foreign key "
        "constraints. When parent entities (such as Users or Projects) undergo mutations or deletions, "
        "corresponding child operations behave in accordance with configured database cascading policies. "
        "The following matrix summarizes the full relational dependencies across the schema:"
    )
    pdf.multi_cell(0, 5.5, overview_text)
    pdf.ln(5)
    
    # Relationships Table widths: Table=40, Column=40, Parent=40, ParentCol=40, Policy=30 -> Total 190
    rel_widths = [40, 40, 40, 40, 30]
    rel_headers = ["Source Table", "Foreign Key", "Parent Table", "Primary Key", "Cascade Policy"]
    
    draw_row(pdf, rel_widths, rel_headers, headers=True, is_main_table=False)
    
    for t_name in sorted(schema.keys()):
        for fk in schema[t_name]['foreign_keys']:
            row_data = [
                t_name,
                fk['COLUMN_NAME'],
                fk['REFERENCED_TABLE_NAME'],
                fk['REFERENCED_COLUMN_NAME'],
                "RESTRICT / CASCADE"
            ]
            draw_row(pdf, rel_widths, row_data, headers=False, is_main_table=False)
            
    # Save PDF file to SEM 2 root
    pdf.output("DesignDesk_Database_Structure.pdf")
    print("Database Schema Specification PDF successfully generated as 'DesignDesk_Database_Structure.pdf'!")

if __name__ == "__main__":
    generate_pdf()
