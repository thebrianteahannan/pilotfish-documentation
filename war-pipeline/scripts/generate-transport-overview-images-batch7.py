#!/usr/bin/env python3
"""Generate overview PNG diagrams for 7 transport deep-dive docs (Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[2] / "Documents" / "_shared" / "overview-images"
W, H = 1000, 320

DIAGRAMS = [
    {
        "slug": "overview-database-table-sql-transport",
        "title": "Database Table (SQL) Transport — what it does",
        "left": "XML rows\n(table + columns)",
        "center_title": "Database Table\n(SQL) Transport",
        "center_bullets": ["Parse XML rows", "INSERT or UPDATE", "Commit JDBC tx"],
        "right_title": "Target SQL\ntable rows",
        "right_bullets": ["One row per element", "Key field upsert"],
        "note": "Expects XML shaped like the Database Table listener output",
    },
    {
        "slug": "overview-ldap-transport",
        "title": "LDAP Transport — what it does",
        "left": "LDIF or XML\nin transaction",
        "center_title": "LDAP\nTransport",
        "center_bullets": ["Optional XML->LDIF", "Parse LDIF entries", "ldapContext.bind"],
        "right_title": "Directory\nentries created",
        "right_bullets": ["Unbind rollback", "on partial failure"],
        "note": "Creates new entries; does not modify existing DNs",
    },
    {
        "slug": "overview-mongodb-transport",
        "title": "MongoDB Transport — what it does",
        "left": "Route transaction\n(+ optional JSON)",
        "center_title": "MongoDB\nTransport",
        "center_bullets": ["Run Mongo command", "Replace tx stream", "Optional callback"],
        "right_title": "JSON result\nin stream",
        "right_bullets": ["Find / Insert / ...", "Callback listener"],
        "note": "Shares MongoDbModuleUtil with MongoDB listener/processor",
    },
    {
        "slug": "overview-legacy-jms-transport",
        "title": "Legacy JMS Transport — what it does",
        "left": "Transaction\nbytes",
        "center_title": "Legacy\nJMS Transport",
        "center_bullets": ["JNDI connect", "Queue or Topic", "BytesMessage send"],
        "right_title": "JMS destination\nreceives message",
        "right_bullets": ["Point-to-point", "or Publish/subscribe"],
        "note": "Legacy module; connection closed after each send",
    },
    {
        "slug": "overview-legacy-websphere-mq-series-transport",
        "title": "Legacy WebSphere MQ Transport — what it does",
        "left": "Transaction\nbytes",
        "center_title": "Legacy WebSphere\nMQ Transport",
        "center_bullets": ["MQQueueManager", "Optional tokenize", "queue.put"],
        "right_title": "MQ Series\nqueue message(s)",
        "right_bullets": ["Optional CorrelID", "Batch-sensitive sync"],
        "note": "Deprecated @class; IBM MQ client libraries required",
    },
    {
        "slug": "overview-msmq-transport",
        "title": "MSMQ Transport — what it does",
        "left": "Transaction\nbytes (UTF-16LE)",
        "center_title": "MSMQ\nTransport",
        "center_bullets": ["Open DIRECT queue", "Build MSMQ Message", "Queue.send"],
        "right_title": "Windows MSMQ\nqueue",
        "right_bullets": ["Host + QueueName", "Message label"],
        "note": "Windows-only (ionic.Msmq); failures logged, not always thrown",
    },
    {
        "slug": "overview-listener-trigger-transport",
        "title": "Listener Trigger Transport — what it does",
        "left": "Route reaches\ntransport stage",
        "center_title": "Listener\nTrigger",
        "center_bullets": ["Activate / deactivate", "Or run one cycle", "Optional wait window"],
        "right_title": "Target listener\nstarts or fires",
        "right_bullets": ["Triggerable path", "or doListening once"],
        "note": "Coordinates other listeners without delivering payload as a sink file",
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
        text = "\n".join(f"* {b}" for b in bullets)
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
