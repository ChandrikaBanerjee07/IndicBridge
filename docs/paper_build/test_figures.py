import sys
sys.path.insert(0, r"C:\Users\Kushal Mandal\Desktop\IndicBridge\docs\paper_build")
from ieee_engine import build_doc, styles, FrameBreak, NextPageTemplate, PageBreak, Spacer
from reportlab.platypus import Paragraph
import figures

doc = build_doc(r"C:\Users\Kushal Mandal\Desktop\IndicBridge\docs\paper_build\figs_test.pdf")
story = [Paragraph("Figure Test", styles["title"]), FrameBreak(), NextPageTemplate("TwoCol")]
for fn in [figures.fig1, figures.fig2, figures.fig3, figures.fig4, figures.fig5, figures.fig6, figures.fig7, figures.fig8]:
    story.append(fn())
    story.append(Spacer(1, 10))
doc.build(story)
print("built ok")
