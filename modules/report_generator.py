import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def generate_report(result, filename="SentinelIQ_Report.pdf"):
    os.makedirs("reports", exist_ok=True)

    filepath = os.path.join("reports", filename)

    document = SimpleDocTemplate(filepath, pagesize=A4)
    styles = getSampleStyleSheet()

    content = [
        Paragraph("SentinelIQ - Threat Investigation Report", styles["Title"]),
        Spacer(1, 20),
        Paragraph(
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["Normal"]
        ),
        Spacer(1, 15),
        Paragraph("Investigation Details", styles["Heading2"]),
        Spacer(1, 10),
        Paragraph(f"Message: {result.get('message', 'N/A')}", styles["BodyText"]),
        Spacer(1, 10),
        Paragraph(f"Prediction: {result.get('prediction', 'N/A')}", styles["BodyText"]),
        Paragraph(f"Confidence: {result.get('confidence', 'N/A')}%", styles["BodyText"]),
        Paragraph(f"Risk Level: {result.get('risk_level', 'N/A')}", styles["BodyText"]),
        Paragraph(f"Risk Score: {result.get('risk_score', 'N/A')}/100", styles["BodyText"]),
        Spacer(1, 20),
        Paragraph(
            "Disclaimer: This report contains automated preliminary analysis. "
            "It does not guarantee that a message or URL is safe or malicious.",
            styles["Italic"]
        )
    ]

    document.build(content)

    return filepath
