"""ReportLab PDF generation with proper text wrapping."""
import tempfile
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def summary_to_pdf(summary: str) -> str:
    """Returns path to generated .pdf temp file."""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    tmp.close()

    doc    = SimpleDocTemplate(tmp.name, pagesize=letter,
                               leftMargin=inch, rightMargin=inch,
                               topMargin=inch, bottomMargin=inch)
    styles = getSampleStyleSheet()
    story  = [Paragraph("PoliGen – Document Summary", styles["Title"]),
               Spacer(1, 0.25 * inch)]

    for line in summary.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 0.1 * inch))
        else:
            safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe, styles["BodyText"]))

    doc.build(story)
    return tmp.name
