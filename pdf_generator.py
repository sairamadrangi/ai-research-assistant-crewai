"""
pdf_generator.py
Converts the Markdown report into a formatted PDF using ReportLab.
"""
import re
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

# Matches [text](url) links or bare URLs
_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)|(https?://[^\s<>)\]]+)")


def _fmt(text: str) -> str:
    """Escape text and apply bold formatting (**bold**)."""
    text = escape(text).replace("`", "")
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def _inline(text: str) -> str:
    """Convert inline Markdown (bold, links) to ReportLab mini-HTML."""
    out, pos = [], 0
    for m in _LINK_RE.finditer(text):
        out.append(_fmt(text[pos:m.start()]))
        if m.group(2):  # [title](url)
            label, url = m.group(1), m.group(2)
        else:           # bare url
            url = m.group(3).rstrip(".,;")
            label = url
        out.append(f'<a href="{escape(url, {chr(34): "&quot;"})}" color="#1a56db">'
                   f"<u>{escape(label)}</u></a>")
        # For bare URLs, trailing punctuation was trimmed, so keep it as text
        pos = m.end() if m.group(2) else m.start() + len(url)
    out.append(_fmt(text[pos:]))
    return "".join(out)


def _footer(canvas, doc):
    """Page number at the bottom of every page."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(A4[0] / 2, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def generate_pdf(topic: str, report_md: str) -> bytes:
    """Build the PDF and return it as bytes (ready for st.download_button)."""
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4, title=f"Research Report - {topic}",
        leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
    )

    base = getSampleStyleSheet()
    s_title = ParagraphStyle("T", parent=base["Title"], fontSize=24, leading=30,
                             textColor=colors.HexColor("#1f2a44"), spaceAfter=10)
    s_meta = ParagraphStyle("M", parent=base["Normal"], fontSize=10,
                            textColor=colors.grey, spaceAfter=4)
    s_h2 = ParagraphStyle("H2", parent=base["Heading2"], fontSize=15, spaceBefore=14,
                          spaceAfter=6, textColor=colors.HexColor("#1f2a44"))
    s_h3 = ParagraphStyle("H3", parent=base["Heading3"], fontSize=12, spaceBefore=8,
                          spaceAfter=4)
    s_body = ParagraphStyle("B", parent=base["BodyText"], fontSize=10.5, leading=15,
                            spaceAfter=6)
    s_bullet = ParagraphStyle("BL", parent=s_body, leftIndent=16, bulletIndent=4)

    # Pull the report title from the first '# ' line, else use the topic
    lines = report_md.strip().splitlines()
    title = f"Research Report: {topic}"
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            title = ln[2:].strip()
            lines = lines[:i] + lines[i + 1:]
            break

    story = [
        Paragraph(escape(title), s_title),
        Paragraph(f"<b>Research Topic:</b> {escape(topic)}", s_meta),
        Paragraph(f"<b>Generated:</b> {datetime.now():%B %d, %Y}", s_meta),
        Spacer(1, 12),
    ]

    for raw in lines:
        line = raw.strip()
        if not line or set(line) <= {"-", "*", "_"}:  # blank line or ---
            continue
        if line.startswith("## "):
            heading = line[3:].strip()
            # Start References on a fresh page
            if heading.lower().startswith("reference"):
                story.append(PageBreak())
            story.append(Paragraph(_fmt(heading), s_h2))
        elif line.startswith("### ") or line.startswith("#### "):
            story.append(Paragraph(_fmt(line.lstrip("#").strip()), s_h3))
        elif line.startswith("# "):
            story.append(Paragraph(_fmt(line[2:]), s_h2))
        elif re.match(r"^[-*•]\s+", line):
            story.append(Paragraph(_inline(re.sub(r"^[-*•]\s+", "", line)),
                                   s_bullet, bulletText="•"))
        elif re.match(r"^\d+[.)]\s+", line):
            num = re.match(r"^(\d+)[.)]\s+", line).group(1)
            story.append(Paragraph(_inline(re.sub(r"^\d+[.)]\s+", "", line)),
                                   s_bullet, bulletText=f"{num}."))
        else:
            story.append(Paragraph(_inline(line), s_body))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buf.getvalue()