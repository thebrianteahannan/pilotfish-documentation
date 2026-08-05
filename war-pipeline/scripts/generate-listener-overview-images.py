#!/usr/bin/env python3
"""Generate overview PNG diagrams for listener deep-dive docs (Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[2] / "Documents" / "_shared" / "overview-images"
W, H = 1000, 320

DIAGRAMS = [
    {
        "slug": "overview-database-polling-sql-listener",
        "title": "Database Polling (SQL) — what it does",
        "left": "SQL-XML file\nor inline SQL",
        "center_title": "Database Polling\n(SQL)",
        "center_bullets": ["Poll on schedule", "Run SQL-XML query", "Emit result rows"],
        "right_title": "Route transactions\n(XML or TEXT)",
        "right_bullets": ["One row = one tx", "(or single stream)"],
        "note": "Connection reused unless Refresh Handler enabled",
    },
    {
        "slug": "overview-ftp-sftp-listener",
        "title": "FTP / SFTP — what it does",
        "left": "Remote FTP/SFTP\nserver folder",
        "center_title": "FTP / SFTP\nListener",
        "center_bullets": ["Connect & list files", "Filter & download", "Start transactions"],
        "right_title": "PilotFish route\n+ file attributes",
        "right_bullets": ["Delete / Move / Keep", "on remote server"],
        "note": "Post-process runs after file is cached",
    },
    {
        "slug": "overview-hl7-llp-listener",
        "title": "HL7 LLP — what it does",
        "left": "HL7 sender\n(TCP / MLLP)",
        "center_title": "HL7 LLP\nListener",
        "center_bullets": ["Accept TCP connections", "Frame MLLP messages", "Parse MSH header"],
        "right_title": "Route + ACK\n(if synchronous)",
        "right_bullets": ["HL7.* attributes", "MLLP response"],
        "note": "PilotFish or HAPI engine selectable",
    },
    {
        "slug": "overview-programmable-trigger-listener",
        "title": "Programmable (Trigger) — what it does",
        "left": "Java code / CLI /\nanother route",
        "center_title": "Programmable\n(Trigger)",
        "center_bullets": ["Register by name", "Accept trigger call", "Dispatch async/sync"],
        "right_title": "Integration\nroute runs",
        "right_bullets": ["Optional response", "stream returned"],
        "note": "No polling — invoked on demand",
    },
    {
        "slug": "overview-restful-web-service-listener",
        "title": "RESTful Web Service — what it does",
        "left": "HTTP client\n(GET/POST/PUT/DELETE)",
        "center_title": "RESTful Web\nService Listener",
        "center_bullets": ["Match service path", "Auth & parse request", "Start transaction"],
        "right_title": "HTTP response\n(if synchronous)",
        "right_bullets": ["Status + body", "from route output"],
        "note": "Registered on eiPlatform HTTP servlet",
    },
    {
        "slug": "overview-database-table-sql-listener",
        "title": "Database Table (SQL) — what it does",
        "left": "Database table\n(new rows)",
        "center_title": "Database Table\n(SQL)",
        "center_bullets": ["Poll on schedule", "SELECT all rows", "Build XML & dispatch"],
        "right_title": "Route transactions\n+ DELETE rows",
        "right_bullets": ["One row or batch", "Key-field delete"],
        "note": "Rows removed from table after pickup",
    },
    {
        "slug": "overview-database-reporting-listener",
        "title": "Database Reporting — what it does",
        "left": "Route stages\n(begin/end/error)",
        "center_title": "Database\nReporting",
        "center_bullets": ["Watch stage events", "Queue reporting rows", "Optional snapshot"],
        "right_title": "Reporting DB\n(properties file)",
        "right_bullets": ["Lookups + inserts", "Async background thread"],
        "note": "Stage listener — not a polling listener",
    },
    {
        "slug": "overview-database-table-insert-stage-listener",
        "title": "Database Table Insert Stage — what it does",
        "left": "Stage events\n(begin/end/error)",
        "center_title": "Table Insert\nStage Listener",
        "center_bullets": ["Match modules", "Build INSERT", "Queue to DB thread"],
        "right_title": "Target table\n(JDBC INSERT)",
        "right_bullets": ["Column map", "Evaluated values"],
        "note": "Inserts audit rows on configured stage events",
    },
    {
        "slug": "overview-directory-zip-listener",
        "title": "Directory ZIP — what it does",
        "left": "Folder / oldest\nsubdirectory",
        "center_title": "Directory\nZIP",
        "center_bullets": ["Poll directory", "ZIP files recursively", "Start one transaction"],
        "right_title": "Route + file list\nattributes",
        "right_bullets": ["Delete / Move / Keep", "entire folder"],
        "note": "Post-process applies to the processed folder",
    },
    {
        "slug": "overview-partial-file-listener",
        "title": "Partial File — what it does",
        "left": "Growing or\npartial files",
        "center_title": "Partial File\nListener",
        "center_bullets": ["Poll by regex", "Read up to length()", "Dispatch snapshot"],
        "right_title": "Route runs\n(file unchanged)",
        "right_bullets": ["Re-poll same file", "No delete/move"],
        "note": "Files are never post-processed",
    },
    {
        "slug": "overview-file-record-forking-listener",
        "title": "File Record Forking — what it does",
        "left": "Large CSV / EDI\n/ HL7 / XML file",
        "center_title": "File Record\nForking",
        "center_bullets": ["Split by record type", "Resume partial files", "Many transactions"],
        "right_title": "Route per batch\n+ fork attributes",
        "right_bullets": ["Delete/Move when done", "Max tx per poll"],
        "note": "Progress tracked across polling cycles",
    },
    {
        "slug": "overview-throttled-file-listener",
        "title": "Throttled File — what it does",
        "left": "Directory of\nfiles",
        "center_title": "Throttled\nFile",
        "center_bullets": ["Cap concurrent files", "Sync per file", "Wait for response"],
        "right_title": "Archive / delete\non completion",
        "right_bullets": ["Response code check", "Sorted pickup"],
        "note": "Requires synchronous route + response processor",
    },
    {
        "slug": "overview-throttled-csv-file-listener",
        "title": "Throttled CSV File — what it does",
        "left": "CSV files\nin folder",
        "center_title": "Throttled\nCSV File",
        "center_bullets": ["Same throttle shell", "Batch by line count", "Optional XML convert"],
        "right_title": "Many sync batches\nper file",
        "right_bullets": ["Header/footer rules", "Validate patterns"],
        "note": "Extends Throttled File — splits CSV before dispatch",
    },
    {
        "slug": "overview-throttled-edi-file-listener",
        "title": "Throttled EDI File — what it does",
        "left": "X12 EDI files\nin folder",
        "center_title": "Throttled\nEDI File",
        "center_bullets": ["Same throttle shell", "Split by segment", "CLM claim mode"],
        "right_title": "Valid mini-EDI\nper batch",
        "right_bullets": ["ISA/GS/ST trailers", "Concurrent batches"],
        "note": "Extends Throttled File — forks EDI before dispatch",
    },
    {
        "slug": "overview-null-empty-trigger-listener",
        "title": "Null (Empty/Trigger) — what it does",
        "left": "Timer on\nfixed interval",
        "center_title": "Null\n(Empty/Trigger)",
        "center_bullets": ["Fire on schedule", "No external input", "Emit empty XML shell"],
        "right_title": "Route runs\nwith XCSData",
        "right_bullets": ["Heartbeat / cron", "test trigger"],
        "note": "Minimal payload — scheduling only",
    },
    {
        "slug": "overview-static-polling-listener",
        "title": "Static Polling — what it does",
        "left": "Fixed file\non disk",
        "center_title": "Static\nPolling",
        "center_bullets": ["Poll on interval", "Read same file", "Start transactions"],
        "right_title": "Route processes\nfile content",
        "right_bullets": ["Repeat payload", "each cycle"],
        "note": "Same input every poll — no directory scan",
    },
    {
        "slug": "overview-process-orchestration-listener",
        "title": "Process Orchestration (Listener) — what it does",
        "left": "Orchestration\nProcessor / Transport",
        "center_title": "Process Orchestration\nListener",
        "center_bullets": ["Wait for event type", "Check components / count", "Fire aggregate or continue"],
        "right_title": "New route\ntransactions",
        "right_bullets": ["Merged XML or", "restored streams"],
        "note": "Consumer side — pairs with Orchestration Processor",
    },
    {
        "slug": "overview-transaction-event-listener",
        "title": "Transaction Event — what it does",
        "left": "Platform txn\nlifecycle events",
        "center_title": "Transaction Event\nListener",
        "center_bullets": ["Filter event types", "Filter stage kinds", "Queue & dequeue logs"],
        "right_title": "Monitoring /\naudit route",
        "right_bullets": ["XML TransactionLog", "per matched event"],
        "note": "Observes other routes — does not mutate them",
    },
    {
        "slug": "overview-saturation-listener",
        "title": "Saturation — what it does",
        "left": "Source directory\n(random pick once)",
        "center_title": "Saturation\nListener",
        "center_bullets": ["Load one file", "Replay on interval", "Flood the engine"],
        "right_title": "Load / stress\ntest route",
        "right_bullets": ["Same payload", "high frequency"],
        "note": "LowSaturationListener — not Statistical Collection",
    },
    {
        "slug": "overview-statistical-collection-listener",
        "title": "Statistical Collection — what it does",
        "left": "Source directory\n(random each cycle)",
        "center_title": "Statistical\nCollection",
        "center_bullets": ["Random batch size", "Async dispatch", "Measure completion"],
        "right_title": "Tab-separated\nstatistics file",
        "right_bullets": ["Throughput / latency", "load metrics"],
        "note": "SaturationListener class — load testing with metrics",
    },
    {
        "slug": "overview-api-xl-listener",
        "title": "API XL — what it does",
        "left": "API XL document\n(input file)",
        "center_title": "API XL\nListener",
        "center_bullets": ["Poll on schedule", "Execute HTTP/XML steps", "Build output stream"],
        "right_title": "Route transaction\n(API response XML)",
        "right_bullets": ["One poll = one tx", "if output produced"],
        "note": "Outbound HTTP calls defined in API XL",
    },
    {
        "slug": "overview-soap-web-service-listener",
        "title": "SOAP Web Service — what it does",
        "left": "SOAP client\n(HTTP POST)",
        "center_title": "SOAP Web Service\nListener",
        "center_bullets": ["Receive SOAP envelope", "Unwrap Body payload", "Start transaction"],
        "right_title": "SOAP/HTTP response\n(if synchronous)",
        "right_bullets": ["Route output", "WSDL on ?wsdl"],
        "note": "Extends HTTP Post; SOAP 1.1/1.2 or autodetect",
    },
    {
        "slug": "overview-http-post-listener",
        "title": "HTTP Post — what it does",
        "left": "HTTP client\n(POST body)",
        "center_title": "HTTP Post\nListener",
        "center_bullets": ["Listen at path", "Auth / SSL optional", "Dispatch transaction"],
        "right_title": "HTTP response\n(if synchronous)",
        "right_bullets": ["Body from route", "Custom status codes"],
        "note": "Registered on HttpPostServlet",
    },
    {
        "slug": "overview-http-get-listener",
        "title": "HTTP Get — what it does",
        "left": "Remote HTTP\nserver URL",
        "center_title": "HTTP Get\nListener",
        "center_bullets": ["Poll URL on interval", "Execute GET request", "Capture response"],
        "right_title": "Route transaction\n(response body)",
        "right_bullets": ["Response headers", "as attributes"],
        "note": "Outbound client listener (not a server endpoint)",
    },
    {
        "slug": "overview-http-form-post-listener",
        "title": "HTTP Form/POST — what it does",
        "left": "HTML form or\nmultipart POST",
        "center_title": "HTTP Form/POST\nListener",
        "center_bullets": ["Listen at path", "Parse form fields", "Convert to XML"],
        "right_title": "Route + HTML\nresponse (optional)",
        "right_bullets": ["Wait for response", "Multipart reply"],
        "note": "Servlet path prefix configurable",
    },
    {
        "slug": "overview-http-form-file-post-listener",
        "title": "HTTP Form File Post — what it does",
        "left": "Multipart POST\nwith file fields",
        "center_title": "HTTP Form File\nPost Listener",
        "center_bullets": ["Parse multipart", "Base64-encode files", "Build XCSData XML"],
        "right_title": "Route transaction\n+ sync response",
        "right_bullets": ["Form fields", "as attributes"],
        "note": "Extends HTTP Post listener base",
    },
    {
        "slug": "overview-http-generic-post-listener",
        "title": "HTTP Generic Post — what it does",
        "left": "HTTP POST\n(any Content-Type)",
        "center_title": "HTTP Generic Post\nListener",
        "center_bullets": ["Content-type routing", "Parse body", "Start transaction"],
        "right_title": "HTTP response\n(if synchronous)",
        "right_bullets": ["Handler-specific", "format preserved"],
        "note": "XML default; multipart/related supported",
    },
    {
        "slug": "overview-redis-listener",
        "title": "Redis — what it does",
        "left": "Redis-XML document\n(input file)",
        "center_title": "Redis\nListener",
        "center_bullets": ["Poll on schedule", "Connect to Redis", "Execute commands"],
        "right_title": "Route transaction\n(command output)",
        "right_bullets": ["One poll = one tx", "if output produced"],
        "note": "EvalXML-style polling listener",
    },
    {
        "slug": "overview-aws-s3-listener",
        "title": "AWS S3 — what it does",
        "left": "S3 bucket\n(prefix / key)",
        "center_title": "AWS S3\nListener",
        "center_bullets": ["Poll on schedule", "List & filter keys", "Get object bytes"],
        "right_title": "PilotFish route\n+ file attributes",
        "right_bullets": ["Delete / Move / Keep", "optional combine"],
        "note": "Delete/move runs after download, before route completes",
    },
    {
        "slug": "overview-aws-sqs-listener",
        "title": "AWS SQS — what it does",
        "left": "SQS queue\n(messages)",
        "center_title": "AWS SQS\nListener",
        "center_bullets": ["Poll or JMS push", "Receive messages", "Start transactions"],
        "right_title": "Route + ack\n(if sync)",
        "right_bullets": ["V1: SDK poll", "V2: JMS consumer"],
        "note": "V2 default; sync ack waits for route response",
    },
    {
        "slug": "overview-google-cloud-storage-listener",
        "title": "Google Cloud Storage — what it does",
        "left": "GCS bucket\n(blob objects)",
        "center_title": "Google Cloud\nStorage Listener",
        "center_bullets": ["Poll on schedule", "List / get blobs", "Start transactions"],
        "right_title": "Route + post-process",
        "right_bullets": ["Delete / Move / Keep", "within GCS"],
        "note": "Auth via JSON service account key file",
    },
    {
        "slug": "overview-hadoop-hdfs-listener",
        "title": "Hadoop HDFS — what it does",
        "left": "HDFS cluster\n(polling dir)",
        "center_title": "Hadoop HDFS\nListener",
        "center_bullets": ["Connect NameNode", "List & filter files", "Read to cache"],
        "right_title": "PilotFish route\n+ file attributes",
        "right_bullets": ["Delete / Move / Keep", "on HDFS"],
        "note": "Post-process runs before dispatch",
    },
    {
        "slug": "overview-kafka-listener",
        "title": "Kafka — what it does",
        "left": "Kafka brokers\n(topics)",
        "center_title": "Kafka\nListener",
        "center_bullets": ["Subscribe topics", "Poll consumer", "Emit records"],
        "right_title": "Integration\nroute runs",
        "right_bullets": ["Offset/partition attrs", "auto-commit optional"],
        "note": "Long-running consumer thread, not timer poll",
    },
    {
        "slug": "overview-rabbitmq-listener",
        "title": "RabbitMQ — what it does",
        "left": "RabbitMQ\nqueue / topic",
        "center_title": "RabbitMQ\nListener",
        "center_bullets": ["Connect & declare", "Push delivery", "Start transaction"],
        "right_title": "ACK / NACK\n(if sync ack)",
        "right_bullets": ["Queue or pub/sub", "prefetch + recovery"],
        "note": "Async mode ACKs before route runs",
    },
    {
        "slug": "overview-mqtt-listener",
        "title": "MQTT — what it does",
        "left": "MQTT broker\n(publishers)",
        "center_title": "MQTT\nListener",
        "center_bullets": ["Connect async client", "Subscribe topics", "On message -> tx"],
        "right_title": "Integration\nroute runs",
        "right_bullets": ["Topic on attribute", "QoS per topic"],
        "note": "Polling interval checks/reconnects only",
    },
    {
        "slug": "overview-as2-listener",
        "title": "AS2 — what it does",
        "left": "Trading partner\n(HTTPS POST)",
        "center_title": "AS2\nListener",
        "center_bullets": ["HTTP POST path", "Decrypt & verify", "Extract payload"],
        "right_title": "Route + MDN\nresponse",
        "right_bullets": ["AS2 headers as attrs", "sync HTTP headers"],
        "note": "Registered on HttpPostServlet at Request Path",
    },
    {
        "slug": "overview-email-pop3-imap-listener",
        "title": "Email (POP3/IMAP) — what it does",
        "left": "Mail server\n(POP3 or IMAP)",
        "center_title": "Email\n(POP3/IMAP)",
        "center_bullets": ["Poll mailbox folder", "Filter by sender/subject", "Extract body or attachments"],
        "right_title": "Route transactions\n+ email attributes",
        "right_bullets": ["Move / flag / delete", "S/MIME decrypt optional"],
        "note": "Post-process runs after dispatch, before folder close",
    },
    {
        "slug": "overview-smtp-server-listener",
        "title": "SMTP Server — what it does",
        "left": "SMTP client\n(sends mail)",
        "center_title": "SMTP Server\nListener",
        "center_bullets": ["Listen on TCP port", "Accept envelope + body", "Queue for processing"],
        "right_title": "Route runs\nper message",
        "right_bullets": ["EnvelopeFrom/To attrs", "Headers + body stream"],
        "note": "Optional TLS; whitelist filters connecting hosts",
    },
    {
        "slug": "overview-generic-socket-listener",
        "title": "Generic Socket — what it does",
        "left": "TCP client\n(custom protocol)",
        "center_title": "Generic\nSocket",
        "center_bullets": ["Accept TCP connections", "Run socket script", "Build transaction data"],
        "right_title": "Route + optional\nsocket reply",
        "right_bullets": ["Read/Write/Switch nodes", "Keep socket open option"],
        "note": "One client handled at a time per listener",
    },
    {
        "slug": "overview-udp-listener",
        "title": "UDP — what it does",
        "left": "UDP sender\n(datagram)",
        "center_title": "UDP\nListener",
        "center_bullets": ["Bind to port", "Receive datagrams", "Start transaction"],
        "right_title": "Route with\nhost/port attrs",
        "right_bullets": ["Payload as bytes", "Max ~65 KB per packet"],
        "note": "Connectionless — one packet = one transaction",
    },
    {
        "slug": "overview-serial-listener",
        "title": "Serial — what it does",
        "left": "Serial device\n(RS-232 / USB)",
        "center_title": "Serial\nListener",
        "center_bullets": ["Open COM port", "Listen by bytes/packet/delimiter", "Emit data chunks"],
        "right_title": "Route per\nreceived chunk",
        "right_bullets": ["Raw byte payload", "jSerialComm backend"],
        "note": "Listening method controls message boundaries",
    },
    {
        "slug": "overview-ldap-search-listener",
        "title": "LDAP Search — what it does",
        "left": "LDAP directory\nserver",
        "center_title": "LDAP\nSearch",
        "center_bullets": ["Connect & authenticate", "Run search filter", "Serialize results"],
        "right_title": "XML transaction\n(XCSData)",
        "right_bullets": ["One poll = one XML doc", "All entries combined"],
        "note": "Polls on schedule like other SQL/LDAP listeners",
    },
    {
        "slug": "overview-execute-command-line-listener",
        "title": "Execute Command Line — what it does",
        "left": "Timer / schedule\n(no external caller)",
        "center_title": "Execute\nCommand Line",
        "center_bullets": ["Poll on interval", "Run OS command", "Capture stdout/stderr"],
        "right_title": "Route with\ncommand output",
        "right_bullets": ["Exit code attribute", "Timeout enforced"],
        "note": "Same command engine as Execute Command Line transport",
    },
    {
        "slug": "overview-vista-rpc-listener",
        "title": "VistA RPC — what it does",
        "left": "VistA RPC\nXML input file",
        "center_title": "VistA RPC\nListener",
        "center_bullets": ["Poll & load XML", "Validate against XSD", "Execute RPC calls"],
        "right_title": "Route with\nRPC result XML",
        "right_bullets": ["Host/access/verify", "Context from config or XML"],
        "note": "Eval-XML engine specialized for VistA broker",
    },
    {
        "slug": "overview-legacy-jms-listener",
        "title": "Legacy JMS — what it does",
        "left": "JMS queue or topic\n(via JNDI)",
        "center_title": "Legacy JMS\nListener",
        "center_bullets": ["Connect to broker", "Receive messages", "Dispatch to route"],
        "right_title": "PilotFish\nroute transactions",
        "right_bullets": ["Message body stream", "JMS header attrs"],
        "note": "Legacy module — v1 poll or v2 push",
    },
    {
        "slug": "overview-legacy-websphere-mq-listener",
        "title": "Legacy WebSphere MQ — what it does",
        "left": "IBM MQ queue\n(host/channel/port)",
        "center_title": "Legacy WebSphere\nMQ Listener",
        "center_bullets": ["Poll on schedule", "MQGET with options", "Start transactions"],
        "right_title": "PilotFish route\n+ optional CorrelID",
        "right_bullets": ["Raw message bytes", "MQ metadata attr"],
        "note": "Legacy module — IBM MQ Java client",
    },
    {
        "slug": "overview-msmq-listener",
        "title": "MSMQ — what it does",
        "left": "Microsoft MSMQ\nqueue (Windows)",
        "center_title": "MSMQ\nListener",
        "center_bullets": ["Open DIRECT queue", "Receive message", "Dispatch body"],
        "right_title": "PilotFish\nroute runs",
        "right_bullets": ["Message body only", "No custom attrs"],
        "note": "Windows-only — ionic MSMQ bridge",
    },
    {
        "slug": "overview-mongodb-listener",
        "title": "MongoDB — what it does",
        "left": "MongoDB cluster\n(connection string)",
        "center_title": "MongoDB\nListener",
        "center_bullets": ["Poll on schedule", "Run Find/Aggregate/etc.", "Emit JSON results"],
        "right_title": "Route transactions\n(JSON payload)",
        "right_bullets": ["One poll = one tx", "Command-dependent output"],
        "note": "Shared Mongo connection pool optional",
    },
    {
        "slug": "overview-splunk-search-listener",
        "title": "Splunk Search — what it does",
        "left": "Splunk instance\n(saved or ad hoc search)",
        "center_title": "Splunk Search\nListener",
        "center_bullets": ["Login via SDK", "Run search job", "Wait for completion"],
        "right_title": "Route transaction\n(XML/JSON/CSV)",
        "right_bullets": ["Result count attrs", "Earliest timestamp"],
        "note": "Polls search on schedule",
    },
    {
        "slug": "overview-socrata-open-data-listener",
        "title": "Socrata Open Data — what it does",
        "left": "Socrata SODA API\n(resource + SoQL)",
        "center_title": "Socrata Open Data\nListener",
        "center_bullets": ["HTTP GET resource", "Basic + app token auth", "Return dataset"],
        "right_title": "PilotFish route\n(JSON or CSV)",
        "right_bullets": ["Full dataset or filtered", "Select All or SoQL"],
        "note": "Polls API on schedule",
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
