#!/usr/bin/env python3
"""Generate overview PNG diagrams for processor deep-dive docs (Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[2] / "Documents" / "_shared" / "overview-images"
W, H = 1000, 320

DIAGRAMS = [
    {
        "slug": "overview-hl7-validation",
        "title": "HL7 Validation — what it does",
        "left": "Pipe-delimited\nHL7 message",
        "center_title": "HL7\nValidation",
        "center_bullets": ["Parse with HAPI", "Check structure", "Set pass/fail attrs"],
        "right_title": "Same HL7 stream\n+ attributes",
        "right_bullets": ["validation.passed", "error_msg (if fail)"],
        "note": "Optional: throw exception on failed validation",
    },
    {
        "slug": "overview-http-response-headers",
        "title": "Http Response Headers — what it does",
        "left": "Route processing\n(synchronous HTTP)",
        "center_title": "Add HTTP\nResponse Headers",
        "center_bullets": ["Read header table", "Merge name/value pairs", "Store on transaction"],
        "right_title": "HTTP listener\nbuilds response",
        "right_bullets": ["StoredHeaders map", "applied at reply"],
        "note": "Does not change the transaction data stream",
    },
    {
        "slug": "overview-http-response-status-code",
        "title": "Http Response Status Code — what it does",
        "left": "Route completes\n(synchronous HTTP)",
        "center_title": "HTTP Response\nStatus Code",
        "center_bullets": ["Pick status code", "Write attribute", "Numeric code only"],
        "right_title": "HTTP listener\nreturns status",
        "right_bullets": ["com.pilotfish.HTTPResponseCode", "e.g. 200, 404"],
        "note": "Used when the listener sends the synchronous response",
    },
    {
        "slug": "overview-regex-into-transaction-attribute",
        "title": "RegEx Into Transaction Attribute — what it does",
        "left": "Transaction data\n(text or XML)",
        "center_title": "RegEx Into\nAttribute",
        "center_bullets": ["Run regex on payload", "First match only", "Capture group -> attr"],
        "right_title": "Same stream\n+ new attribute",
        "right_bullets": ["Custom attr name", "Matched substring"],
        "note": "No match = attribute not set (no error)",
    },
    {
        "slug": "overview-static-file",
        "title": "Static File — what it does",
        "left": "File or folder\non disk",
        "center_title": "Static\nFile",
        "center_bullets": ["Load file bytes", "Or folder as XML list", "Replace tx stream"],
        "right_title": "Route continues\nwith file content",
        "right_bullets": ["Optional delete", "Optional move"],
        "note": "Post-process runs after content is loaded",
    },
    {
        "slug": "overview-xpath-evaluation",
        "title": "XPath Evaluation — what it does",
        "left": "XML transaction\ndata stream",
        "center_title": "XPath\nEvaluation",
        "center_bullets": ["Evaluate XPath rows", "Map results to attrs", "Saxon (default)"],
        "right_title": "Same XML stream\n+ attributes",
        "right_bullets": ["Optional globals", "Optional process scope"],
        "note": "Empty XPath results are skipped",
    },
    {
        "slug": "overview-xpath-forking",
        "title": "XPath Forking — what it does",
        "left": "One XML\ndocument",
        "center_title": "XPath\nForking",
        "center_bullets": ["XPath selects nodes", "One fork per node", "Assign ForkingID"],
        "right_title": "Multiple child\ntransactions",
        "right_bullets": ["Each node -> XML", "Source optional"],
        "note": "Parent stream replaced with <Null /> after fork",
    },
    {
        "slug": "overview-xslt-transformation",
        "title": "XSLT Transformation — what it does",
        "left": "Input XML\n+ XSLT file",
        "center_title": "XSLT\nTransformation",
        "center_bullets": ["Pick Xalan or Saxon", "Apply stylesheet", "Pass parameters"],
        "right_title": "Transformed\nXML output",
        "right_bullets": ["Replaces data stream", "Optional template cache"],
        "note": "Stylesheet lives in the route resource folder",
    },
]


def font(size, bold=False):
    paths = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def rounded_rect(draw, xy, fill, outline="#2C3E50", width=2, radius=12):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def arrow(draw, x1, y1, x2, y2):
    draw.line([(x1, y1), (x2 - 12, y2)], fill="#2C3E50", width=3)
    draw.polygon([(x2, y2), (x2 - 14, y2 - 7), (x2 - 14, y2 + 7)], fill="#2C3E50")


def draw_box(draw, box, title, color, bullets=None, title_font=None, body_font=None):
    rounded_rect(draw, box, color)
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    draw.multiline_text((cx, y0 + 14), title, fill="#1A5276", font=title_font, anchor="ma", align="center")
    if bullets:
        text = "\n".join(f"• {b}" for b in bullets)
        draw.multiline_text((cx, (y0 + y1) // 2 + 10), text, fill="#2C3E50", font=body_font, anchor="mm", align="center", spacing=6)


def render(d):
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    tf = font(16, bold=True)
    bf = font(13)
    nf = font(11)
    title_font = font(18, bold=True)

    draw.text((W // 2, 18), d["title"], fill="#1A5276", font=title_font, anchor="ma")

    draw_box(draw, (30, 70, 250, 250), d["left"], "#D6EAF8", title_font=tf, body_font=bf)
    draw_box(draw, (360, 55, 640, 265), d["center_title"], "#D5F5E3", d["center_bullets"], tf, bf)
    draw_box(draw, (730, 70, 970, 250), d["right_title"], "#FCF3CF", d["right_bullets"], tf, bf)

    arrow(draw, 255, 160, 355, 160)
    arrow(draw, 645, 160, 725, 160)

    draw.text((W // 2, H - 22), d["note"], fill="#566573", font=nf, anchor="ma")

    out = OUT / f"{d['slug']}.png"
    img.save(out)
    print(f"Wrote {out}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for d in DIAGRAMS:
        render(d)


if __name__ == "__main__":
    main()
