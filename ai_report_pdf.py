"""
PDF report generation helper. Uses reportlab if available; falls back to plain text.
"""
from io import BytesIO

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False


def build_pdf_bytes(report_text: str, title: str = "Clinical AI Report") -> bytes:
    """Return PDF bytes for the provided report text.

    If reportlab is not available, returns plain-text bytes with .txt content.
    """
    if REPORTLAB_AVAILABLE:
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        margin = 40
        y = height - margin

        # Title
        c.setFont("Helvetica-Bold", 14)
        c.drawString(margin, y, title)
        y -= 24

        # Draw lines of the report; wrap as needed
        c.setFont("Helvetica", 10)
        max_width = width - 2 * margin
        for paragraph in report_text.split('\n'):
            if not paragraph:
                y -= 8
                continue
            # simple wrapping
            words = paragraph.split(' ')
            line = ''
            for w in words:
                test = (line + ' ' + w).strip()
                if c.stringWidth(test, "Helvetica", 10) <= max_width:
                    line = test
                else:
                    c.drawString(margin, y, line)
                    y -= 14
                    line = w
                    if y < margin:
                        c.showPage()
                        y = height - margin
                        c.setFont("Helvetica", 10)
            if line:
                c.drawString(margin, y, line)
                y -= 14
                if y < margin:
                    c.showPage()
                    y = height - margin
                    c.setFont("Helvetica", 10)

        c.showPage()
        c.save()
        buffer.seek(0)
        return buffer.getvalue()
    else:
        # Fallback: return plain text bytes
        return report_text.encode('utf-8')
