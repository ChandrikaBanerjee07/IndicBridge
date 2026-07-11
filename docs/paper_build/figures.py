"""Figure definitions (compact, single-column flowcharts + result charts)."""
from ieee_engine import flowchart, figure_block, bar_chart_drawing, COL_W
from reportlab.lib import colors

CW = COL_W


def fig1():
    H = 330
    cx = CW / 2.0
    c6 = [CW * (2 * i + 1) / 12.0 for i in range(6)]
    c3 = [CW * (1/6), CW * (3/6), CW * (5/6)]
    nodes = {
        "user": (cx, 312, 100, 18, "User"),
        "fe": (cx, 283, 150, 18, "React + TypeScript Frontend"),
        "api": (cx, 254, 150, 18, "FastAPI REST API Layer"),
        "txt": (c6[0], 214, 40, 26, "Text Transl."),
        "sp": (c6[1], 214, 40, 26, "Speech Pipe."),
        "ocr": (c6[2], 214, 40, 26, "OCR Pipe."),
        "doc": (c6[3], 214, 40, 26, "Document Pipe."),
        "anly": (c6[4], 214, 40, 26, "Analytics"),
        "bench": (c6[5], 214, 32, 26, "Bench-mark"),
        "core": (cx, 165, 210, 34, "Translation Core: Language Detection, Preprocessing, Model Router, IndicTrans2, Postprocessing"),
        "tcache": (c3[0], 112, 80, 22, "Translation Cache"),
        "mcache": (c3[1], 112, 80, 22, "Model Weight Cache (Disk)"),
        "mongo": (c3[2], 112, 80, 22, "MongoDB (Status/Analytics)"),
    }
    edges = [
        ("user", "fe"), ("fe", "api"),
        ("api", "txt"), ("api", "sp"), ("api", "ocr"), ("api", "doc"), ("api", "anly"), ("api", "bench"),
        ("txt", "core"), ("sp", "core"), ("ocr", "core"), ("doc", "core"), ("bench", "core"),
        ("core", "tcache"), ("core", "mcache"), ("anly", "mongo"),
    ]
    d = flowchart(CW, H, nodes, edges, font_size=5.4)
    return figure_block(d, 1, "Overall architecture of the IndicBridge multimodal neural machine translation framework.")


def fig2():
    H = 320
    cx = CW / 2.0
    nodes = {
        "in": (cx, 303, 150, 18, "Text Input"),
        "val": (cx, 275, 150, 18, "Input Validation"),
        "lang": (cx, 247, 190, 22, "Source Language Detection / User Selection"),
        "norm": (cx, 219, 150, 18, "Unicode Normalization"),
        "pre": (cx, 191, 190, 18, "Text Preprocessing (Script-Aware)"),
        "route": (cx, 163, 190, 18, "Translation Direction Selection"),
        "cache": (cx, 133, 150, 22, "Cache Lookup"),
        "infer": (cx * 0.55, 97, 130, 22, "IndicTrans2 Inference (Cache Miss)"),
        "hit": (cx * 1.55, 97, 130, 22, "Cached Translation (Cache Hit)"),
        "post": (cx * 0.55, 63, 130, 22, "Safe Postprocessing"),
        "upd": (cx * 0.55, 33, 130, 18, "Update Cache"),
        "out": (cx, 9, 170, 18, "Translated Output"),
    }
    edges = [
        ("in", "val"), ("val", "lang"), ("lang", "norm"), ("norm", "pre"), ("pre", "route"), ("route", "cache"),
        ("cache", "infer", "miss"), ("cache", "hit", "hit"),
        ("infer", "post"), ("post", "upd"), ("upd", "out"), ("hit", "out"),
    ]
    d = flowchart(CW, H, nodes, edges, font_size=5.6)
    return figure_block(d, 2, "Core translation workflow and inference pipeline.")


def fig3():
    H = 320
    cx = CW / 2.0
    nodes = {
        "req": (cx, 303, 160, 18, "FastAPI Request"),
        "svc": (cx, 275, 160, 18, "Translation Service"),
        "lock": (cx, 247, 160, 18, "Pipeline Lock (Acquire)"),
        "pre": (cx, 217, 190, 22, "Preprocessing (Isolated Worker Process)"),
        "inf": (cx, 185, 190, 26, "IndicTrans2 Inference (Main Process, Model Resident)"),
        "post": (cx, 153, 190, 22, "Postprocessing (Isolated Worker Process)"),
        "ok": (cx * 0.55, 119, 110, 22, "Success"),
        "to": (cx * 1.55, 119, 110, 22, "Timeout / Failure"),
        "ret": (cx * 0.55, 87, 130, 18, "Return Output"),
        "term": (cx * 1.55, 87, 130, 18, "Terminate Worker"),
        "join": (cx * 1.55, 59, 130, 18, "Join + Cleanup"),
        "err": (cx * 1.55, 29, 150, 22, "Controlled Translation Error"),
        "unlock": (cx, 5, 170, 18, "Pipeline Lock (Release)"),
    }
    edges = [
        ("req", "svc"), ("svc", "lock"), ("lock", "pre"), ("pre", "inf"), ("inf", "post"),
        ("post", "ok"), ("post", "to"),
        ("ok", "ret"), ("to", "term"), ("term", "join"), ("join", "err"),
        ("ret", "unlock"), ("err", "unlock"),
    ]
    d = flowchart(CW, H, nodes, edges, font_size=5.6)
    return figure_block(d, 3, "Process-isolated reliability architecture for bounded translation postprocessing.")


def fig4():
    H = 210
    cx = CW / 2.0
    nodes = {
        "a": (cx, 195, 170, 18, "Audio Input (Upload)"),
        "b": (cx, 167, 170, 18, "Duration Validation"),
        "c": (cx, 139, 170, 18, "Whisper Transcription"),
        "d": (cx, 111, 170, 18, "Shared Text Translation Pathway (Fig. 2)"),
        "e": (cx, 81, 170, 22, "MMS-TTS Synthesis"),
        "f": (cx, 53, 170, 18, "WAV Audio Encoding"),
        "g": (cx, 20, 200, 26, "Response: Transcription + Translation + Audio"),
    }
    edges = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e"), ("e", "f"), ("f", "g")]
    d = flowchart(CW, H, nodes, edges, font_size=5.8)
    return figure_block(d, 4, "End-to-end speech translation pipeline.")


def fig5():
    H = 222
    cx = CW / 2.0
    nodes = {
        "a": (cx, 207, 170, 18, "Image Input (Upload)"),
        "b": (cx, 178, 200, 22, "EasyOCR Detection (CRAFT-Based)"),
        "c": (cx, 147, 200, 22, "Text Regions + Per-Region Confidence"),
        "d": (cx, 116, 170, 18, "Text Aggregation (Reading Order)"),
        "e": (cx * 0.55, 80, 120, 22, "Overall OCR Confidence"),
        "f": (cx * 1.55, 80, 120, 22, "Shared Translation Pathway (Fig. 2)"),
        "g": (cx * 1.55, 46, 120, 18, "Translated Text"),
        "h": (cx, 14, 200, 22, "Response: Extracted Text + Confidence + Translation"),
    }
    edges = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e"), ("d", "f"), ("f", "g"), ("e", "h"), ("g", "h")]
    d = flowchart(CW, H, nodes, edges, font_size=5.6)
    return figure_block(d, 5, "OCR-assisted image translation workflow.")


def fig6():
    H = 236
    cx = CW / 2.0
    nodes = {
        "a": (cx, 219, 200, 18, "Document Input (TXT / DOCX / PDF)"),
        "b": (cx, 191, 200, 18, "Format-Specific Text Extraction"),
        "c": (cx, 163, 200, 18, "Paragraph Structure Preservation"),
        "d": (cx, 135, 170, 18, "Long-Paragraph Chunking"),
        "e": (cx, 107, 200, 18, "Shared Translation Pathway (Fig. 2)"),
        "f": (cx, 79, 200, 18, "Translated Segment Reassembly"),
        "g": (cx, 51, 190, 18, "Indic Unicode Font Selection"),
        "h": (cx, 20, 200, 22, "Reconstructed Translated Document"),
    }
    edges = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e"), ("e", "f"), ("f", "g"), ("g", "h")]
    d = flowchart(CW, H, nodes, edges, font_size=5.6)
    return figure_block(d, 6, "Document extraction, translation, and reconstruction pipeline.")


def fig7():
    d = bar_chart_drawing(CW, 150, ["Success", "Failed", "Timeout"], [100, 0, 0],
                            "Number of Requests", "100-Request Stress Test Outcome", max_val=110)
    return figure_block(d, 7, "Outcome distribution of the 100-request reliability stress test.")


def fig8():
    d1 = bar_chart_drawing(CW, 108, ["Initial", "Final"], [26, 26], "Threads", "(a) Thread Count", max_val=32)
    d2 = bar_chart_drawing(CW, 108, ["Initial", "Final"], [1, 1], "Processes", "(b) Process Count", max_val=2)
    d3 = bar_chart_drawing(CW, 108, ["Initial", "Final"], [2789, 2786], "Memory (MB)", "(c) Resident Memory (MB)", max_val=3200)
    from reportlab.platypus import KeepTogether, Paragraph, Spacer
    from ieee_engine import styles
    cap = Paragraph("Fig. 8. Resource stability before and after sequential translation stress testing.", styles["caption"])
    return KeepTogether([d1, Spacer(1, 2), d2, Spacer(1, 2), d3, cap])
