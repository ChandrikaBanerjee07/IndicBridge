import sys
sys.path.insert(0, r"C:\Users\Kushal Mandal\Desktop\IndicBridge\docs\paper_build")
from ieee_engine import (build_doc, styles, P, heading, equation_row, ieee_table,
                          flowchart, figure_block, bar_chart_drawing, FrameBreak,
                          NextPageTemplate, PageBreak, Spacer, COL_W)
from reportlab.platypus import Paragraph
from reportlab.lib import colors

doc = build_doc(r"C:\Users\Kushal Mandal\Desktop\IndicBridge\docs\paper_build\smoke.pdf")

story = []
story.append(Paragraph("IndicBridge: Smoke Test Title", styles["title"]))
story.append(Paragraph("Author One, Dept, Institution", styles["author"]))
story.append(FrameBreak())
story.append(NextPageTemplate("TwoCol"))

story.append(Paragraph("<b>Abstract</b>&mdash;This is a smoke test abstract paragraph to verify the two column first page template flows correctly from the header frame into column one and then column two without clipping or overlap issues in the reportlab based rendering engine.", styles["body_noindent"]))
story.append(Spacer(1, 8))
story.append(heading("I. INTRODUCTION"))
story.append(P("This is a body paragraph. " * 40))
story.append(P("This is a second body paragraph. " * 40))

nodes = {
    "u": (COL_W/2, 150, 90, 20, "User"),
    "f": (COL_W/2, 110, 90, 20, "Frontend"),
    "a": (COL_W/2, 70, 90, 20, "API Layer"),
}
edges = [("u","f"), ("f","a")]
d = flowchart(COL_W, 180, nodes, edges)
story.append(figure_block(d, 1, "Smoke test figure caption."))

story.append(ieee_table("Smoke Test Table", ["Col A", "Col B"], [["1","2"],["3","4"]], [1,1], "I"))

story.append(equation_row("y* = argmax P(y | x)", 1))

bc = bar_chart_drawing(COL_W, 140, ["Success","Fail","Timeout"], [100,0,0], "Count", "Outcome")
story.append(figure_block(bc, 7, "Smoke test bar chart."))

doc.build(story, )
print("built ok")
