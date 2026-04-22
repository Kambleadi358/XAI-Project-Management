import csv
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from flask import send_file

def export_projects_csv(projects):
    """Generates a CSV file from project records."""
    output = io.StringIO()
    writer = csv.writer(output)
    header = [
        'ID', 'Name', 'Domain', 'Size (LOC)', 'Team Size', 'Experience (Yrs)', 
        'Clarity', 'Volatility (%)', 'Methodology', 'Constraint', 
        'Predicted Effort (PM)', 'Predicted Cost (INR)', 
        'Predicted Risk', 'Actual Cost (INR)', 'Variance (INR)'
    ]
    writer.writerow(header)
    for p in projects:
        writer.writerow([
            p.id, p.name, p.domain, p.project_size, p.team_size, p.team_experience,
            p.requirement_clarity, p.requirement_volatility, p.development_methodology,
            p.schedule_constraint, p.predicted_effort,
            p.predicted_cost_inr, p.predicted_risk, p.actual_cost, p.cost_variance
        ])
    
    output.seek(0)
    return io.BytesIO(output.getvalue().encode('utf-8'))

def generate_project_pdf(project):
    """Generates a detailed PDF report for a single project."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph(f"Project Estimation Report: {project.name}", styles['Title']))
    elements.append(Spacer(1, 12))

    # Project Details Table
    data = [
        ["Attribute", "Value"],
        ["Domain", project.domain],
        ["Project Size", f"{project.project_size} LOC"],
        ["Team Size", f"{project.team_size} members"],
        ["Requirement Clarity", project.requirement_clarity],
        ["Predicted Effort", f"{project.predicted_effort} Person-Months"],
        ["Predicted Cost", f"INR {project.predicted_cost_inr:,.0f}"],
        ["Schedule Risk", project.predicted_risk]
    ]
    if project.actual_cost:
        data.append(["Actual Cost", f"INR {project.actual_cost:,.2f}"])
        data.append(["Cost Variance", f"INR {project.cost_variance:,.2f}"])

    t = Table(data, colWidths=[200, 200])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(t)
    elements.append(Spacer(1, 24))

    # Academic Disclaimer
    elements.append(Paragraph("<b>Explanation Summary:</b>", styles['Heading3']))
    elements.append(Paragraph(
        "This estimation is generated using an Explainable AI (XAI) framework. "
        "Regression models calculate effort and cost based on socio-technical drivers, "
        "while a Decision Tree classifies schedule risk based on requirement volatility "
        "and clarity levels.", styles['Normal']))

    doc.build(elements)
    buffer.seek(0)
    return buffer
