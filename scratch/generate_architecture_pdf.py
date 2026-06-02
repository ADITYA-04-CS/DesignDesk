import os
import datetime
from fpdf import FPDF

class Architecture_PDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font('Arial', 'B', 10)
            self.set_text_color(0, 0, 0)
            self.cell(150, 8, 'DESIGNDESK APP - ARCHITECTURAL DESIGN & UML DOCUMENTATION', 0, 0, 'L')
            self.set_font('Arial', 'I', 9)
            self.set_text_color(100, 116, 139)
            self.cell(127, 8, f'Page {self.page_no()}', 0, 0, 'R')
            self.ln(8)
            
            # Divider line
            self.set_draw_color(0, 0, 0)
            self.set_line_width(0.5)
            self.line(10, 18, 287, 18)
            self.ln(4)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.set_text_color(100, 116, 139)
            self.cell(0, 10, 'CONFIDENTIAL - DESIGNDESK SYSTEM ARCHITECTURE PLATFORM SPECIFICATION', 0, 0, 'C')

def generate_pdf():
    pdf = Architecture_PDF(orientation='L', unit='mm', format='A4')
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # ---------------------------------------------------------
    # COVER PAGE (Landscape Minimalist Black)
    # ---------------------------------------------------------
    pdf.add_page()
    # Border Frame
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(1.0)
    pdf.rect(10, 10, 277, 190, 'D')
    
    pdf.set_y(45)
    pdf.set_x(25)
    pdf.set_font('Arial', 'B', 14)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 8, 'SYSTEM DESIGN & TECHNICAL ARCHITECTURE BLUEPRINTS', 0, 0, 'L')
    pdf.ln(12)
    
    pdf.set_x(25)
    pdf.set_font('Arial', 'B', 28)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 14, 'DESIGNDESK APPLICATION', 0, 0, 'L')
    pdf.ln(14)
    pdf.set_x(25)
    pdf.cell(0, 14, 'UML ARCHITECTURE DIAGRAMS', 0, 0, 'L')
    pdf.ln(18)
    
    pdf.set_x(25)
    pdf.set_font('Arial', '', 11.5)
    pdf.set_text_color(51, 65, 85)
    intro_txt = (
        "A formal collection of high-fidelity architectural specifications mapping the db_workbench_app "
        "relational data schematics, use case system boundaries, business workflow activity pathways, "
        "asynchronous sequence lifelines, physical network deployment topologies, module decomposition layers, "
        "and logical model entities."
    )
    pdf.multi_cell(230, 6.0, intro_txt)
    
    pdf.set_y(150)
    pdf.set_x(25)
    pdf.set_font('Arial', 'B', 9.5)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(100, 6, f"Generation Date: {datetime.date.today().strftime('%B %d, %Y')}", 0, 0, 'L')
    pdf.cell(100, 6, "Designed By: Google Deepmind Antigravity Pair Programmer", 0, 0, 'L')
    
    # ---------------------------------------------------------
    # DIAGRAM PAGES (Pulling from premium directory)
    # ---------------------------------------------------------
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
        pdf.add_page()
        
        # Section title and description
        pdf.set_y(22)
        pdf.set_font('Arial', 'B', 13)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 6, title, 0, 0, 'L')
        pdf.ln(6)
        
        pdf.set_font('Arial', 'I', 9.5)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 6, f"Description: {desc}", 0, 0, 'L')
        
        # Add Diagram Image
        pdf.image(img_path, x=23.5, y=36, w=250, h=156.25)
        
    pdf.output("DesignDesk_Architecture_Diagrams.pdf")
    print("Architecture Diagrams PDF successfully generated as 'DesignDesk_Architecture_Diagrams.pdf'!")

if __name__ == "__main__":
    generate_pdf()
