import datetime
import docx
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

def generate_docx():
    doc = Document()
    
    # Configure first section to Landscape
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    
    # Swap margins for Landscape (Word compatibility)
    new_width, new_height = section.page_height, section.page_width
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = new_width
    section.page_height = new_height
    
    # Title
    title_p = doc.add_paragraph()
    title_run = title_p.add_run("DESIGNDESK APPLICATION")
    title_run.font.name = "Arial"
    title_run.font.size = Pt(26)
    title_run.font.bold = True
    title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    sub_p = doc.add_paragraph()
    sub_run = sub_p.add_run("UML Architectural Design & Specifications Documentation")
    sub_run.font.name = "Arial"
    sub_run.font.size = Pt(14)
    sub_run.font.italic = True
    sub_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    doc.add_paragraph(f"Generated Date: {datetime.date.today().strftime('%B %d, %Y')}\n")
    
    # Description
    p_desc = doc.add_paragraph()
    desc_run = p_desc.add_run(
        "This specification is a compilation of all primary software, database, network, and logic blueprints "
        "defining the DesignDesk interior management platform."
    )
    desc_run.font.name = "Arial"
    desc_run.font.size = Pt(10.5)
    
    doc.add_page_break()
    
    # Diagrams mapping (pulling from premium directory)
    diagrams = [
        ("1. Entity Relationship Diagram", "project_documentation_diagrams/diagram_erd.png", "Detailed database schematic tracing all InnoDB persistent entities and relational constraints."),
        ("2. Use case Diagram", "project_documentation_diagrams/diagram_use_case.png", "System boundary associations outlining client actor pathways and administrator access control limits."),
        ("3. Activity Diagram", "project_documentation_diagrams/diagram_activity.png", "Algorithmic decision tree mapping lead acquisition, consultation, assignment, and delivery checkpoints."),
        ("4. Sequence Diagram", "project_documentation_diagrams/diagram_sequence.png", "Asynchronous HTTP REST API lifespan tracking database cursor dispatch loops."),
        ("5. Deployment Diagram", "project_documentation_diagrams/diagram_deployment.png", "Client web runtime, Flask server engines, and MySQL port hosting network configurations."),
        ("6. Module Hierarchy Diagram", "project_documentation_diagrams/diagram_module_hierarchy.png", "Decoupled tier layering mapping DOM layouts, endpoint routes, and persistent storage drivers."),
        ("7. Class diagram", "project_documentation_diagrams/diagram_class.png", "Object entities blueprint mapping primary database tables to backend service methods.")
    ]
    
    for title, img_path, desc in diagrams:
        h = doc.add_paragraph()
        h_run = h.add_run(title)
        h_run.font.name = "Arial"
        h_run.font.size = Pt(14)
        h_run.font.bold = True
        
        p_info = doc.add_paragraph()
        p_info_run = p_info.add_run(f"Description: {desc}")
        p_info_run.font.name = "Arial"
        p_info_run.font.size = Pt(9.5)
        p_info_run.font.italic = True
        
        # Add Image
        doc.add_picture(img_path, width=Inches(8.5))
        
        # Spacer
        doc.add_paragraph("\n")
        
        # Page break for next diagram except the last one
        if title != diagrams[-1][0]:
            doc.add_page_break()
            
    try:
        doc.save("DesignDesk_Architecture_Diagrams.docx")
        print("Architecture Diagrams Word Document successfully generated as 'DesignDesk_Architecture_Diagrams.docx'!")
    except PermissionError:
        try:
            backup_name = "DesignDesk_Architecture_Diagrams_Updated.docx"
            doc.save(backup_name)
            print(f"Permission denied: 'DesignDesk_Architecture_Diagrams.docx' was locked. Saved as '{backup_name}' instead!")
        except PermissionError:
            backup_name2 = "DesignDesk_Architecture_Diagrams_Premium.docx"
            doc.save(backup_name2)
            print(f"Both documents locked. Saved as '{backup_name2}' instead!")

if __name__ == "__main__":
    generate_docx()
