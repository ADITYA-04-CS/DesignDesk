import json
import datetime
import re
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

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

def parse_type(db_type):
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

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def generate_docx():
    with open("scratch/db_schema.json", "r") as f:
        schema = json.load(f)
        
    doc = Document()
    
    # Page setup
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Title
    title_p = doc.add_paragraph()
    title_run = title_p.add_run("DESIGNDESK DATABASE STRUCTURE")
    title_run.font.name = "Arial"
    title_run.font.size = Pt(20)
    title_run.font.bold = True
    title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    subtitle_p = doc.add_paragraph()
    sub_run = subtitle_p.add_run("Technical Specification & Schema Reference")
    sub_run.font.name = "Arial"
    sub_run.font.size = Pt(11)
    sub_run.font.italic = True
    subtitle_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    doc.add_paragraph(f"Generated Date: {datetime.date.today().strftime('%B %d, %Y')}\n")
    
    # Divider line
    p_div = doc.add_paragraph()
    p_div_run = p_div.add_run("—" * 60)
    p_div_run.font.bold = True
    
    # ---------------------------------------------------------
    # DATA DICTIONARY TABLES
    # ---------------------------------------------------------
    # Column width ratio matching A4 printable size
    col_widths = [Inches(1.3), Inches(0.8), Inches(0.6), Inches(1.1), Inches(2.7)]
    
    for t_name in sorted(schema.keys()):
        h = doc.add_paragraph()
        h_run = h.add_run(f"Table: {t_name}")
        h_run.font.name = "Arial"
        h_run.font.size = Pt(14)
        h_run.font.bold = True
        
        # Table Grid (Clean black borders matching user image)
        table = doc.add_table(rows=1, cols=5)
        table.style = 'Table Grid'
        
        # Headers
        hdr_cells = table.rows[0].cells
        headers = ["Field Name", "Field Type", "Field Size", "Constraints", "Description"]
        for idx, text in enumerate(headers):
            hdr_cells[idx].text = text
            for p in hdr_cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    r.font.name = "Arial"
                    r.font.size = Pt(9.5)
                    r.font.bold = True
            hdr_cells[idx].width = col_widths[idx]
            set_cell_margins(hdr_cells[idx], top=80, bottom=80, left=100, right=100)
            
        # Rows
        for col in schema[t_name]['columns']:
            row_cells = table.add_row().cells
            
            # 1. Parse type and size
            base_type, size_val = parse_type(col['Type'])
            
            # 2. Map constraints
            constraints_list = []
            if col['Key'] == "PRI":
                constraints_list.append("PK")
            is_fk = False
            for fk in schema[t_name]['foreign_keys']:
                if fk['COLUMN_NAME'] == col['Field']:
                    is_fk = True
                    break
            if is_fk:
                constraints_list.append("FK")
            if col['Key'] == "UNI":
                constraints_list.append("UNI")
            if col['Null'] == "YES":
                if not is_fk and col['Key'] != "PRI":
                    constraints_list.append("NULL")
            else:
                if col['Key'] != "PRI":
                    constraints_list.append("NOT NULL")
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
                col['Field'],
                base_type,
                size_val,
                constraints_str,
                description
            ]
            
            for idx, text in enumerate(row_data):
                row_cells[idx].text = text
                row_cells[idx].width = col_widths[idx]
                set_cell_margins(row_cells[idx], top=80, bottom=80, left=100, right=100)
                
                for p in row_cells[idx].paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    for r in p.runs:
                        r.font.name = "Arial"
                        r.font.size = Pt(8.5)
                        if idx == 0:
                            r.font.bold = True
                            
        doc.add_paragraph("\n")
        
    doc.save("DesignDesk_Database_Structure.docx")
    print("Database Schema Specification Word Document successfully generated as 'DesignDesk_Database_Structure.docx'!")

if __name__ == "__main__":
    generate_docx()
