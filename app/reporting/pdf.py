"""ReportLab PDF generation."""

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors


def build_experiment_pdf(title: str, sections: dict, metadata: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
    for index, (heading, content) in enumerate(sections.items(), 1):
        story.append(Paragraph(f"{index}. {heading}", styles["Heading2"]))
        story.append(Paragraph(str(content).replace("\n", "<br/>"), styles["BodyText"]))
        story.append(Spacer(1, 8))
    meta_rows = [["Software", str(metadata.get("software_version",""))],
                 ["Constants", str(metadata.get("constants",""))],
                 ["Engine", str(metadata.get("engine","Python"))],
                 ["Assumptions", str(metadata.get("assumptions",""))]]
    story.append(Table(meta_rows, style=TableStyle([
        ("BACKGROUND",(0,0),(0,-1),colors.HexColor("#e8eef6")),
        ("GRID",(0,0),(-1,-1),0.5,colors.grey),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
    ])))
    doc.build(story)
    return buffer.getvalue()
