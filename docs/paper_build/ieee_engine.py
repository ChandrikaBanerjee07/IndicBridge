"""Reusable IEEE two-column PDF rendering engine (reportlab-based).

Provides: page templates (title-header first page + two-column body,
plus a full-width template for wide tables), paragraph/heading/caption
styles, a compact flowchart-drawing helper, a bar-chart helper, and an
IEEE-style table builder with a caption placed above the table.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, FrameBreak, NextPageTemplate, PageBreak, Image
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.legends import Legend
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Registers the real Times New Roman TrueType family (as opposed to
# reportlab's built-in base-14 "Times-Roman", which is restricted to
# WinAnsi/Latin-1 and silently draws any other glyph as a solid box) so
# Latin-Extended diacritics in author names (e.g. "Ł", "ć") render
# correctly. Falls back to the base-14 fonts if the TTFs are unavailable.
try:
    pdfmetrics.registerFont(TTFont("Times-Roman", r"C:\Windows\Fonts\times.ttf"))
    pdfmetrics.registerFont(TTFont("Times-Bold", r"C:\Windows\Fonts\timesbd.ttf"))
    pdfmetrics.registerFont(TTFont("Times-Italic", r"C:\Windows\Fonts\timesi.ttf"))
    pdfmetrics.registerFont(TTFont("Times-BoldItalic", r"C:\Windows\Fonts\timesbi.ttf"))
except Exception:
    pass

# Registers a pan-Indic Unicode font (Microsoft's Nirmala UI, shipped with
# Windows) so Devanagari/Tamil/Telugu/Bengali/etc. glyphs actually render.
INDIC_FONT = "Times-Roman"
try:
    pdfmetrics.registerFont(TTFont("Nirmala", r"C:\Windows\Fonts\Nirmala.ttc", subfontIndex=0))
    INDIC_FONT = "Nirmala"
except Exception:
    pass


def has_non_latin(text):
    # Indic Brahmic-script Unicode blocks (Devanagari through Malayalam);
    # the RIGHTWARDS ARROW (U+2192) used elsewhere in tables/prose renders
    # fine in Times-Roman's WinAnsi encoding, so it is deliberately excluded
    # from this check to avoid needlessly switching fonts for it.
    return any(0x0900 <= ord(ch) <= 0x0D7F for ch in text)

PAGE_W, PAGE_H = A4
MARGIN = 14 * mm
COL_GAP = 6 * mm
COL_W = (PAGE_W - 2 * MARGIN - COL_GAP) / 2.0
HEADER_H = 50 * mm  # title + authors region on page 1

# ---------------------------------------------------------------- styles ---

FONT = "Times-Roman"
FONT_B = "Times-Bold"
FONT_I = "Times-Italic"

styles = {}

styles["title"] = ParagraphStyle(
    "title", fontName=FONT_B, fontSize=17, leading=21, alignment=TA_CENTER,
    spaceAfter=10,
)
styles["author"] = ParagraphStyle(
    "author", fontName=FONT, fontSize=10.5, leading=13, alignment=TA_CENTER,
    spaceAfter=2,
)
styles["abstract_head"] = ParagraphStyle(
    "abstract_head", fontName=FONT_B, fontSize=9, leading=11, alignment=TA_JUSTIFY,
    spaceAfter=4, spaceBefore=4, firstLineIndent=0,
)
styles["body"] = ParagraphStyle(
    "body", fontName=FONT, fontSize=9.0, leading=10.3, alignment=TA_JUSTIFY,
    firstLineIndent=10, spaceAfter=2.2,
)
styles["body_noindent"] = ParagraphStyle(
    "body_noindent", parent=styles["body"], firstLineIndent=0,
)
styles["h1"] = ParagraphStyle(
    "h1", fontName=FONT_B, fontSize=10.5, leading=12.5, alignment=TA_CENTER,
    spaceBefore=5, spaceAfter=3,
)
styles["h2"] = ParagraphStyle(
    "h2", fontName=FONT_I, fontSize=9.2, leading=11, alignment=TA_LEFT,
    spaceBefore=4, spaceAfter=1.5,
)
styles["caption"] = ParagraphStyle(
    "caption", fontName=FONT, fontSize=8.0, leading=9.5, alignment=TA_JUSTIFY,
    spaceBefore=2, spaceAfter=5,
)
styles["table_caption"] = ParagraphStyle(
    "table_caption", fontName=FONT, fontSize=8.0, leading=9.5, alignment=TA_CENTER,
    spaceBefore=3, spaceAfter=2,
)
styles["table_cell"] = ParagraphStyle(
    "table_cell", fontName=FONT, fontSize=7.2, leading=8.6, alignment=TA_LEFT,
)
styles["table_cell_center"] = ParagraphStyle(
    "table_cell_center", fontName=FONT, fontSize=7.2, leading=8.6, alignment=TA_CENTER,
)
styles["table_head"] = ParagraphStyle(
    "table_head", fontName=FONT_B, fontSize=7.2, leading=8.6, alignment=TA_CENTER,
)
styles["table_cell_indic"] = ParagraphStyle(
    "table_cell_indic", parent=styles["table_cell"], fontName=INDIC_FONT,
)
styles["table_cell_indic_center"] = ParagraphStyle(
    "table_cell_indic_center", parent=styles["table_cell_center"], fontName=INDIC_FONT,
)
styles["body_indic"] = ParagraphStyle(
    "body_indic", parent=styles["body"], fontName=INDIC_FONT,
)
styles["equation"] = ParagraphStyle(
    "equation", fontName=FONT_I, fontSize=10, leading=13, alignment=TA_CENTER,
)
styles["eqnum"] = ParagraphStyle(
    "eqnum", fontName=FONT, fontSize=9.5, leading=13, alignment=TA_CENTER,
)
styles["ref"] = ParagraphStyle(
    "ref", fontName=FONT, fontSize=8.6, leading=10.6, alignment=TA_JUSTIFY,
    leftIndent=10, firstLineIndent=-10, spaceAfter=3.5,
)
styles["kw"] = ParagraphStyle(
    "kw", fontName=FONT_I, fontSize=9.5, leading=12, alignment=TA_JUSTIFY,
    firstLineIndent=10, spaceBefore=4, spaceAfter=6,
)
styles["algo_title"] = ParagraphStyle(
    "algo_title", fontName=FONT_B, fontSize=8.4, leading=10, alignment=TA_LEFT,
    spaceBefore=3, spaceAfter=1,
)
styles["algo_line"] = ParagraphStyle(
    "algo_line", fontName="Courier", fontSize=6.6, leading=7.8, alignment=TA_LEFT,
    leftIndent=4,
)

# ------------------------------------------------------------ doc setup ---

def build_doc(path):
    doc = BaseDocTemplate(
        path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=MARGIN, bottomMargin=MARGIN,
        title="IndicBridge: A Context-Aware Multimodal Neural Machine Translation Framework for Indian Regional Languages Using IndicTrans2",
        author="IndicBridge Research Team",
    )

    header_frame = Frame(MARGIN, PAGE_H - MARGIN - HEADER_H, PAGE_W - 2 * MARGIN, HEADER_H,
                          id="header", showBoundary=0, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=6)
    col1_p1 = Frame(MARGIN, MARGIN, COL_W, PAGE_H - 2 * MARGIN - HEADER_H,
                     id="col1p1", showBoundary=0, leftPadding=0, rightPadding=4, topPadding=0, bottomPadding=0)
    col2_p1 = Frame(MARGIN + COL_W + COL_GAP, MARGIN, COL_W, PAGE_H - 2 * MARGIN - HEADER_H,
                     id="col2p1", showBoundary=0, leftPadding=4, rightPadding=0, topPadding=0, bottomPadding=0)

    col1 = Frame(MARGIN, MARGIN, COL_W, PAGE_H - 2 * MARGIN,
                 id="col1", showBoundary=0, leftPadding=0, rightPadding=4, topPadding=0, bottomPadding=0)
    col2 = Frame(MARGIN + COL_W + COL_GAP, MARGIN, COL_W, PAGE_H - 2 * MARGIN,
                 id="col2", showBoundary=0, leftPadding=4, rightPadding=0, topPadding=0, bottomPadding=0)

    full = Frame(MARGIN, MARGIN, PAGE_W - 2 * MARGIN, PAGE_H - 2 * MARGIN,
                 id="full", showBoundary=0, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    def draw_page_number(canvas, doc_):
        canvas.saveFont if False else None

    def on_page(canvas, doc_):
        canvas.setFont(FONT, 8)
        canvas.drawCentredString(PAGE_W / 2.0, MARGIN / 2.0, str(doc_.page))

    templates = [
        PageTemplate(id="First", frames=[header_frame, col1_p1, col2_p1], onPage=on_page),
        PageTemplate(id="TwoCol", frames=[col1, col2], onPage=on_page),
        PageTemplate(id="FullWidth", frames=[full], onPage=on_page),
    ]
    doc.addPageTemplates(templates)
    return doc


# --------------------------------------------------------------- helpers ---

def P(text, style="body"):
    return Paragraph(text, styles[style])


def heading(number_and_title, level=1):
    style = "h1" if level == 1 else "h2"
    return Paragraph(number_and_title, styles[style])


def equation_row(eq_html, number):
    t = Table([[Paragraph(eq_html, styles["equation"]), Paragraph(f"({number})", styles["eqnum"])]],
               colWidths=[COL_W - 34, 34])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def ieee_table(caption_text, header_row, data_rows, col_widths, table_number, full_width=False):
    width = (PAGE_W - 2 * MARGIN) if full_width else COL_W
    if col_widths is None:
        n = len(header_row)
        col_widths = [width / n] * n
    else:
        scale = width / sum(col_widths)
        col_widths = [w * scale for w in col_widths]

    def cellp(txt, head=False, center=False):
        if head:
            return Paragraph(txt, styles["table_head"])
        indic = has_non_latin(txt)
        if center:
            return Paragraph(txt, styles["table_cell_indic_center"] if indic else styles["table_cell_center"])
        return Paragraph(txt, styles["table_cell_indic"] if indic else styles["table_cell"])

    header = [cellp(h, head=True) for h in header_row]
    body_rows = []
    for row in data_rows:
        body_rows.append([cellp(str(c), center=(i > 0)) for i, c in enumerate(row)])

    tbl = Table([header] + body_rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.85, 0.85, 0.85)),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    cap = Paragraph(f"TABLE {table_number}<br/>{caption_text}", styles["table_caption"])
    return KeepTogether([cap, tbl, Spacer(1, 3)])


# ------------------------------------------------------------ flowcharts ---

def _wrap_text_lines(text, max_chars):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def flowchart(width, height, nodes, edges, font_size=6.4, box_fill=colors.Color(0.93, 0.95, 0.98)):
    """nodes: dict id -> (cx, cy, w, h, label[, fill]) in points, origin bottom-left.
    edges: list of (from_id, to_id) OR (from_id, to_id, label)."""
    d = Drawing(width, height)

    def anchor(node_id, side):
        cx, cy, w, h = nodes[node_id][:4]
        if side == "top":
            return cx, cy + h / 2.0
        if side == "bottom":
            return cx, cy - h / 2.0
        if side == "left":
            return cx - w / 2.0, cy
        return cx + w / 2.0, cy

    def best_sides(a, b):
        ax, ay, aw, ah = nodes[a][:4]
        bx, by, bw, bh = nodes[b][:4]
        if abs(ay - by) >= abs(ax - bx):
            return ("bottom", "top") if ay > by else ("top", "bottom")
        else:
            return ("right", "left") if ax < bx else ("left", "right")

    # edges first (so boxes draw on top of lines)
    for edge in edges:
        a, b = edge[0], edge[1]
        label = edge[2] if len(edge) > 2 else None
        sa, sb = best_sides(a, b)
        x1, y1 = anchor(a, sa)
        x2, y2 = anchor(b, sb)
        d.add(Line(x1, y1, x2, y2, strokeColor=colors.black, strokeWidth=0.8))
        # arrowhead near (x2,y2)
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        ah_len, ah_w = 4.2, 2.6
        p1 = (x2, y2)
        p2 = (x2 - ah_len * math.cos(ang) + ah_w * math.sin(ang), y2 - ah_len * math.sin(ang) - ah_w * math.cos(ang))
        p3 = (x2 - ah_len * math.cos(ang) - ah_w * math.sin(ang), y2 - ah_len * math.sin(ang) + ah_w * math.cos(ang))
        d.add(Polygon(points=[p1[0], p1[1], p2[0], p2[1], p3[0], p3[1]], fillColor=colors.black, strokeColor=colors.black))
        if label:
            mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            d.add(String(mx, my + 2, label, fontName=FONT_I, fontSize=font_size - 0.8,
                          textAnchor="middle", fillColor=colors.black))

    for node_id, spec in nodes.items():
        cx, cy, w, h, label = spec[0], spec[1], spec[2], spec[3], spec[4]
        fill = spec[5] if len(spec) > 5 else box_fill
        d.add(Rect(cx - w / 2.0, cy - h / 2.0, w, h, rx=4, ry=4,
                    fillColor=fill, strokeColor=colors.black, strokeWidth=0.8))
        max_chars = max(8, int(w / (font_size * 0.62)))
        lines = _wrap_text_lines(label, max_chars)
        line_h = font_size + 1.4
        total_h = line_h * len(lines)
        y0 = cy + total_h / 2.0 - font_size * 0.85
        for i, line in enumerate(lines):
            d.add(String(cx, y0 - i * line_h, line, fontName=FONT, fontSize=font_size,
                          textAnchor="middle", fillColor=colors.black))
    return d


def figure_block(drawing, number, caption_text, full_width=False):
    cap = Paragraph(f"Fig. {number}. {caption_text}", styles["caption"])
    return KeepTogether([drawing, cap])


def bar_chart_drawing(width, height, categories, values, y_label, title_text, max_val=None, bar_color=colors.Color(0.30, 0.45, 0.65)):
    d = Drawing(width, height)
    chart = VerticalBarChart()
    chart.x = 38
    chart.y = 28
    chart.height = height - 46
    chart.width = width - 55
    chart.data = [values]
    chart.categoryAxis.categoryNames = categories
    chart.categoryAxis.labels.fontName = FONT
    chart.categoryAxis.labels.fontSize = 7
    chart.valueAxis.labels.fontName = FONT
    chart.valueAxis.labels.fontSize = 7
    chart.valueAxis.valueMin = 0
    if max_val:
        chart.valueAxis.valueMax = max_val
    chart.bars[0].fillColor = bar_color
    chart.barLabels.fontName = FONT
    chart.barLabels.fontSize = 7
    chart.barLabelFormat = "%d"
    chart.barLabels.dy = 4
    d.add(chart)
    d.add(String(width / 2.0, height - 10, title_text, fontName=FONT_B, fontSize=7.6, textAnchor="middle"))
    d.add(String(10, height / 2.0, y_label, fontName=FONT, fontSize=6.6, textAnchor="middle", angle=90))
    return d
