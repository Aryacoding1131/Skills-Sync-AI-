
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO

def generate_report(result):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph("SkillSync AI - Analysis Report", styles["Title"])
    )

    content.append(Spacer(1, 0.3 * inch))

    for key, value in result.items():

        content.append(
            Paragraph(
                key.replace("_", " ").title(),
                styles["Heading2"]
            )
        )

        if isinstance(value, list):
            value = ", ".join(str(x) for x in value)

        content.append(
            Paragraph(str(value), styles["BodyText"])
        )

        content.append(Spacer(1, 0.2 * inch))

    doc.build(content)

    buffer.seek(0)

    return buffer
