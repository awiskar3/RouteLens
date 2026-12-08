from io import BytesIO
from typing import Any


def incident_pdf(title: str, prefix: str, status: str, severity: str, summary: str, evidence: dict[str, Any]) -> bytes:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 56
    pdf.setTitle(title)
    pdf.setFont("Helvetica-Bold", 18); pdf.drawString(48, y, title); y -= 32
    pdf.setFont("Helvetica", 11)
    for label, value in (("Prefix", prefix), ("Status", status), ("Severity", severity)):
        pdf.drawString(48, y, f"{label}: {value}"); y -= 18
    y -= 8; pdf.setFont("Helvetica-Bold", 12); pdf.drawString(48, y, "Summary"); y -= 18
    pdf.setFont("Helvetica", 10)
    for line in _wrap(summary, 95): pdf.drawString(48, y, line); y -= 14
    y -= 10; pdf.setFont("Helvetica-Bold", 12); pdf.drawString(48, y, "Evidence"); y -= 18
    pdf.setFont("Courier", 9)
    for line in _wrap(str(evidence), 105):
        if y < 48: pdf.showPage(); y = height - 48; pdf.setFont("Courier", 9)
        pdf.drawString(48, y, line); y -= 12
    pdf.save()
    return buffer.getvalue()


def _wrap(value: str, width: int) -> list[str]:
    words = value.split()
    lines: list[str] = []; current = ""
    for word in words:
        if len(current) + len(word) + 1 > width:
            lines.append(current); current = word
        else:
            current = f"{current} {word}".strip()
    if current: lines.append(current)
    return lines
