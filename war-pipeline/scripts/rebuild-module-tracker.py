#!/usr/bin/env python3
"""Rebuild PilotFish Module Documentation Tracker with current PDFs + % complete."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path("/Users/brianhannan/Documents/PilotFish Documentation")
DOCS = ROOT / "Documents"
OUT = DOCS / "General" / "Process"
WAR_DIR = ROOT / "PilotFish WARs"
DEMOS = Path("/Users/brianhannan/Documents/PilotFish Sandbox/Clients/Demos")

# Explicit (kind, ui_type) -> PDF slug stem between PilotFish- and -Reference
SLUG_MAP = {
    ("Listener", "Directory / File"): "Directory-Listener",
    ("Listener", "Database Polling (SQL)"): "Database-Polling-SQL-Listener",
    ("Listener", "FTP / SFTP"): "FTP-SFTP-Listener",
    ("Listener", "HL7 LLP"): "HL7-LLP-Listener",
    ("Listener", "Programmable (Trigger)"): "Programmable-Trigger-Listener",
    ("Listener", "RESTful Web Service"): "RESTful-Web-Service-Listener",
    ("Listener", "API XL"): "API-XL-Listener",
    ("Listener", "SOAP Web Service"): "SOAP-Web-Service-Listener",
    ("Listener", "HTTP Post"): "HTTP-Post-Listener",
    ("Listener", "HTTP Get"): "HTTP-Get-Listener",
    ("Listener", "HTTP Form/POST"): "HTTP-Form-POST-Listener",
    ("Listener", "HTTP Form File Post"): "HTTP-Form-File-Post-Listener",
    ("Listener", "HTTP Generic Post"): "HTTP-Generic-Post-Listener",
    ("Listener", "Redis"): "Redis-Listener",
    ("Listener", "AWS S3"): "AWS-S3-Listener",
    ("Listener", "AWS SQS"): "AWS-SQS-Listener",
    ("Listener", "Google Cloud Storage"): "Google-Cloud-Storage-Listener",
    ("Listener", "Hadoop HDFS"): "Hadoop-HDFS-Listener",
    ("Listener", "Kafka"): "Kafka-Listener",
    ("Listener", "RabbitMQ"): "RabbitMQ-Listener",
    ("Listener", "MQTT"): "MQTT-Listener",
    ("Listener", "AS2"): "AS2-Listener",
    ("Listener", "Database Table (SQL)"): "Database-Table-SQL-Listener",
    ("Listener", "Database Reporting"): "Database-Reporting-Listener",
    ("Listener", "Database Table Insert Stage Listener"): "Database-Table-Insert-Stage-Listener",
    ("Listener", "Directory ZIP"): "Directory-ZIP-Listener",
    ("Listener", "Partial File Listener"): "Partial-File-Listener",
    ("Listener", "File Record Forking"): "File-Record-Forking-Listener",
    ("Listener", "Throttled File"): "Throttled-File-Listener",
    ("Listener", "Throttled CSV File"): "Throttled-CSV-File-Listener",
    ("Listener", "Throttled EDI File"): "Throttled-EDI-File-Listener",
    ("Listener", "Email (POP3/IMAP)"): "Email-POP3-IMAP-Listener",
    ("Listener", "SMTP Server"): "SMTP-Server-Listener",
    ("Listener", "Generic Socket"): "Generic-Socket-Listener",
    ("Listener", "UDP"): "UDP-Listener",
    ("Listener", "Serial"): "Serial-Listener",
    ("Listener", "LDAP Search"): "LDAP-Search-Listener",
    ("Listener", "Execute Command Line"): "Execute-Command-Line-Listener",
    ("Listener", "VistA RPC"): "VistA-RPC-Listener",
    ("Listener", "Legacy - JMS"): "Legacy-JMS-Listener",
    ("Listener", "Legacy - WebSphere MQ Series Listener"): "Legacy-WebSphere-MQ-Listener",
    ("Listener", "MSMQ Listener"): "MSMQ-Listener",
    ("Listener", "MongoDB"): "MongoDB-Listener",
    ("Listener", "Splunk Search"): "Splunk-Search-Listener",
    ("Listener", "Socrata Open Data"): "Socrata-Open-Data-Listener",
    ("Listener", "Null (Empty/Trigger)"): "Null-Empty-Trigger-Listener",
    ("Listener", "Static Polling"): "Static-Polling-Listener",
    ("Listener", "Process Orchestration"): "Process-Orchestration-Listener",
    ("Listener", "Transaction Event Listener"): "Transaction-Event-Listener",
    ("Listener", "Saturation"): "Saturation-Listener",
    ("Listener", "Statistical Collection"): "Statistical-Collection-Listener",
    # Processors / transports / routing (existing)
    ("Processor", "Data Attribute Swapper"): "Data-Attribute-Swapper",
    ("Processor", "Execute Script"): "Execute-Script",
    ("Processor", "Process Orchestration"): "Orchestration-Processor",
    ("Processor", "EDI Identification"): "EDI-Identification",
    ("Processor", "Attribute Population"): "Attribute-Population",
    ("Processor", "Database (SQL)"): "Database-SQL-Processor",
    ("Processor", "EDI"): "EDI-Transformation",
    ("Processor", "EDI SNIP Validation"): "EDI-SNIP-Validation",
    ("Processor", "File Writing"): "File-Writing",
    ("Processor", "HL7 Validation"): "HL7-Validation",
    ("Processor", "Http Response Headers"): "Http-Response-Headers",
    ("Processor", "Http Response Status Code"): "Http-Response-Status-Code",
    ("Processor", "RegEx Into Transaction Attribute"): "RegEx-Into-Transaction-Attribute",
    ("Processor", "Static File"): "Static-File",
    ("Processor", "XPath Evaluation"): "XPath-Evaluation",
    ("Processor", "XPath"): "XPath-Forking",
    ("Processor", "XSLT Transformation"): "XSLT-Transformation",
("Processor", "AL3 Compression"): "AL3-Compression",
    ("Processor", "AL3 Decompression"): "AL3-Decompression",
    ("Processor", "AL3 Delimiting"): "AL3-Delimiting",
    ("Processor", "API XL"): "API-XL-Processor",
    ("Processor", "AWS STS Role Token Retrieval"): "AWS-STS-Role-Token-Retrieval",
    ("Processor", "AWS Secret Retrieval"): "AWS-Secret-Retrieval",
    ("Processor", "AWS Textract"): "AWS-Textract",
    ("Processor", "AWS Transcribe"): "AWS-Transcribe",
    ("Processor", "Ant Project Execution"): "Ant-Project-Execution",
    ("Processor", "Attribute Assertion"): "Attribute-Assertion",
    ("Processor", "Attribute Concatenation"): "Attribute-Concatenation",
    ("Processor", "Attribute Removal"): "Attribute-Removal",
    ("Processor", "Attributes to XML Content"): "Attributes-to-XML-Content",
    ("Processor", "Authentication"): "Authentication",
    ("Processor", "Automatic Character Encoding"): "Automatic-Character-Encoding",
    ("Processor", "Azure Blob Storage"): "Azure-Blob-Storage",
    ("Processor", "Azure File Storage"): "Azure-File-Storage",
    ("Processor", "Base64 (Input)"): "Base64-Input",
    ("Processor", "Base64 (Output)"): "Base64-Output",
    ("Processor", "Blank XML Into Data"): "Blank-XML-Into-Data",
    ("Processor", "Byte Order Mark (BOM) Removal"): "BOM-Removal",
    ("Processor", "Call Route"): "Call-Route",
    ("Processor", "Character Encoding"): "Character-Encoding",
    ("Processor", "Command Line Data Escaping"): "Command-Line-Data-Escaping",
    ("Processor", "Command Line XML Generator"): "Command-Line-XML-Generator",
    ("Processor", "Compare to Reference XML File"): "Compare-to-Reference-XML-File",
    ("Processor", "Compression (ZIP)"): "Compression-ZIP",
    ("Processor", "Content Wrapping"): "Content-Wrapping",
    ("Processor", "Counter"): "Counter",
    ("Processor", "DICOM Operation"): "DICOM-Operation",
    ("Processor", "DOC Text Extractor"): "DOC-Text-Extractor",
    ("Processor", "Database Metadata Listing"): "Database-Metadata-Listing",
    ("Processor", "Database Query Processor"): "Database-Query-Processor",
    ("Processor", "Debug Processor"): "Debug-Processor",
    ("Processor", "Decompression (ZIP)"): "Decompression-ZIP",
    ("Processor", "Directory Concatenation"): "Directory-Concatenation",
    ("Processor", "Directory Listing"): "Directory-Listing",
    ("Processor", "Duplication Check"): "Duplication-Check",
    ("Processor", "EBCDIC (Input)"): "EBCDIC-Input",
    ("Processor", "EBCDIC (Output)"): "EBCDIC-Output",
    ("Processor", "EDI 999 Generation"): "EDI-999-Generation",
    ("Processor", "EDI Validation"): "EDI-Validation",
    ("Processor", "EDI to Key Values"): "EDI-to-Key-Values",
    ("Processor", "Email Operation"): "Email-Operation",
    ("Processor", "End of Line Conversion"): "End-of-Line-Conversion",
    ("Processor", "Excel Sheet Converter"): "Excel-Sheet-Converter",
    ("Processor", "Exception Thrower"): "Exception-Thrower",
    ("Processor", "Execute Command Line"): "Execute-Command-Line",
    ("Processor", "Execute XQuery"): "Execute-XQuery",
    ("Processor", "FOP Processor"): "FOP-Processor",
    ("Processor", "File Deletion"): "File-Deletion",
    ("Processor", "File Initialization Processor"): "File-Initialization",
    ("Processor", "File Operation"): "File-Operation",
    ("Processor", "File Time Setter"): "File-Time-Setter",
    ("Processor", "GZIP Compression"): "GZIP-Compression",
    ("Processor", "GZIP Decompression"): "GZIP-Decompression",
    ("Processor", "HL7 Identification"): "HL7-Identification",
    ("Processor", "Hex (Output)"): "Hex-Output",
    ("Processor", "HttpResponse to Stored Headers"): "HttpResponse-to-Stored-Headers",
    ("Processor", "JDBC Lookup Context Manager"): "JDBC-Lookup-Context-Manager",
    ("Processor", "JSON Formatting"): "JSON-Formatting",
    ("Processor", "JSON Web Token Generator"): "JSON-Web-Token-Generator",
    ("Processor", "JSON Web Token Validation"): "JSON-Web-Token-Validation",
    ("Processor", "Jasper Reports"): "Jasper-Reports",
    ("Processor", "Java Objects (Input)"): "Java-Objects-Input",
    ("Processor", "Java Objects (Output)"): "Java-Objects-Output",
    ("Processor", "LLM XL"): "LLM-XL",
    ("Processor", "Listener Trigger"): "Listener-Trigger",
    ("Processor", "Log Message"): "Log-Message",
    ("Processor", "MD5 Hashing"): "MD5-Hashing",
    ("Processor", "MIME Attachments Input"): "MIME-Attachments-Input",
    ("Processor", "MIME Attachments Output"): "MIME-Attachments-Output",
    ("Processor", "MIME Configured Input"): "MIME-Configured-Input",
    ("Processor", "MIME Configured Output"): "MIME-Configured-Output",
    ("Processor", "MTOM Input"): "MTOM-Input",
    ("Processor", "MTOM Output"): "MTOM-Output",
    ("Processor", "Multipage TIFF to XML"): "Multipage-TIFF-to-XML",
    ("Processor", "Namespace XML"): "Namespace-XML",
    ("Processor", "OGNL Joining Processor"): "OGNL-Joining",
    ("Processor", "OpenAI"): "OpenAI",
    ("Processor", "PDF Filling"): "PDF-Filling",
    ("Processor", "PDF Flatten Processor"): "PDF-Flatten",
    ("Processor", "PDF Merge Processor"): "PDF-Merge",
    ("Processor", "PDF Text Extractor"): "PDF-Text-Extractor",
    ("Processor", "PDF To XML"): "PDF-To-XML",
    ("Processor", "Pause Transaction"): "Pause-Transaction",
    ("Processor", "Peek"): "Peek",
    ("Processor", "PostgreSQL Copy"): "PostgreSQL-Copy",
    ("Processor", "Properties to Attributes"): "Properties-to-Attributes",
    ("Processor", "RTF Text Extractor"): "RTF-Text-Extractor",
    ("Processor", "RabbitMQ Response"): "RabbitMQ-Response",
    ("Processor", "Read/Write Attributes"): "Read-Write-Attributes",
    ("Processor", "Record Extension"): "Record-Extension",
    ("Processor", "Regular Expression (RegEx)"): "Regular-Expression-RegEx",
    ("Processor", "SHA1 Hashing"): "SHA1-Hashing",
    ("Processor", "SOAP Attachment"): "SOAP-Attachment",
    ("Processor", "SOAP MTOM Unwrap Processor"): "SOAP-MTOM-Unwrap",
    ("Processor", "SOAP Unwrap"): "SOAP-Unwrap",
    ("Processor", "SOAP Wrap"): "SOAP-Wrap",
    ("Processor", "Schema Validation"): "Schema-Validation",
    ("Processor", "Skip SNIP Validation Rules"): "Skip-SNIP-Validation-Rules",
    ("Processor", "Splunk Event Logging"): "Splunk-Event-Logging",
    ("Processor", "Static Attribute Map"): "Static-Attribute-Map",
    ("Processor", "Store Attribute"): "Store-Attribute",
    ("Processor", "Stream Normalizer"): "Stream-Normalizer",
    ("Processor", "Synchronous Response"): "Synchronous-Response",
    ("Processor", "TAR Compression"): "TAR-Compression",
    ("Processor", "TAR Decompression"): "TAR-Decompression",
    ("Processor", "Text RegEx Processor"): "Text-RegEx",
    ("Processor", "Throttling Response"): "Throttling-Response",
    ("Processor", "Token Introspection Validation"): "Token-Introspection-Validation",
    ("Processor", "Transaction Audit"): "Transaction-Audit",
    ("Processor", "Transaction Data Population"): "Transaction-Data-Population",
    ("Processor", "Transaction Database Insertion"): "Transaction-Database-Insertion",
    ("Processor", "Transformation Service Processor"): "Transformation-Service",
    ("Processor", "URL Decoder"): "URL-Decoder",
    ("Processor", "UTF16 Decoding"): "UTF16-Decoding",
    ("Processor", "Validation"): "Validation",
    ("Processor", "VistA RPC Processor"): "VistA-RPC-Processor",
    ("Processor", "XML Formatting"): "XML-Formatting",
    ("Processor", "XML Normalization"): "XML-Normalization",
    ("Processor", "XML Wrap"): "XML-Wrap",
    ("Processor", "XPath (Un)Escaping"): "XPath-UnEscaping",
    ("Processor", "XPath Encoding"): "XPath-Encoding",
    ("Processor", "XPath Insertion"): "XPath-Insertion",
    ("Processor", "XPath Value Retrieval"): "XPath-Value-Retrieval",
    ("Processor", "ZIP Archive Compression"): "ZIP-Archive-Compression",
    ("Processor", "ZIP Archive Decompression"): "ZIP-Archive-Decompression",
    ("Processor", "ZIP Decompress To Directory"): "ZIP-Decompress-To-Directory",
    ("Processor", "eForms Filling Processor"): "eForms-Filling",
    ("Routing", "Conditional Node Router"): "Conditional-Node-Router",
    ("Transport", "Directory / File"): "Directory-File-Transport",
    ("Transport", "Database (SQL)"): "Database-SQL-Transport",
    ("Transport", "HL7 MLLP (Simple)"): "HL7-MLLP-Simple-Transport",
    ("Transport", "Route to Route"): "Route-to-Route-Transport",
    ("Transport", "Synchronous Response"): "Synchronous-Response-Transport",
    ("Transport", "OciObjectStorageTransport"): "OCI-Object-Storage-Transport",
    ("Transport", "API XL"): "API-XL-Transport",
    ("Transport", "AS2"): "AS2-Transport",
    ("Transport", "AWS S3"): "AWS-S3-Transport",
    ("Transport", "AWS SNS"): "AWS-SNS-Transport",
    ("Transport", "AWS SQS"): "AWS-SQS-Transport",
    ("Transport", "Ant"): "Ant-Transport",
    ("Transport", "CLI Response"): "CLI-Response-Transport",
    ("Transport", "Database Table (SQL)"): "Database-Table-SQL-Transport",
    ("Transport", "Email (SMTP)"): "Email-SMTP-Transport",
    ("Transport", "Execute Command Line"): "Execute-Command-Line-Transport",
    ("Transport", "FTP / SFTP"): "FTP-SFTP-Transport",
    ("Transport", "Generic Socket"): "Generic-Socket-Transport",
    ("Transport", "Google Cloud Storage"): "Google-Cloud-Storage-Transport",
    ("Transport", "HTTP Form Post"): "HTTP-Form-Post-Transport",
    ("Transport", "HTTP Post"): "HTTP-Post-Transport",
    ("Transport", "Hadoop HDFS"): "Hadoop-HDFS-Transport",
    ("Transport", "Kafka"): "Kafka-Transport",
    ("Transport", "LDAP"): "LDAP-Transport",
    ("Transport", "Legacy - JMS"): "Legacy-JMS-Transport",
    ("Transport", "Legacy - WebSphere MQ Series Transport"): "Legacy-WebSphere-MQ-Series-Transport",
    ("Transport", "Listener Trigger"): "Listener-Trigger-Transport",
    ("Transport", "MQTT"): "MQTT-Transport",
    ("Transport", "MSMQ Transport"): "MSMQ-Transport",
    ("Transport", "MongoDB"): "MongoDB-Transport",
    ("Transport", "NULL Transport"): "NULL-Transport",
    ("Transport", "Ping / Fail"): "Ping-Fail-Transport",
    ("Transport", "Process Orchestration"): "Process-Orchestration-Transport",
    ("Transport", "RESTful Web Service"): "RESTful-Web-Service-Transport",
    ("Transport", "RabbitMQ"): "RabbitMQ-Transport",
    ("Transport", "Redis"): "Redis-Transport",
    ("Transport", "SOAP Web Service"): "SOAP-Web-Service-Transport",
    ("Transport", "Socrata Open Data"): "Socrata-Open-Data-Transport",
    ("Transport", "Splunk Event Logging"): "Splunk-Event-Logging-Transport",
    ("Transport", "UDP"): "UDP-Transport",
    ("Transport", "VistA RPC"): "VistA-RPC-Transport",
}


def folder_kind(name: str) -> str | None:
    return {
        "Listeners": "Listener",
        "Processors": "Processor",
        "Transports": "Transport",
        "Routing": "Routing",
    }.get(name)


def main() -> None:
    inv = json.loads((OUT / "module-inventory-26R1.11.json").read_text())
    progress_path = OUT / "tracker-progress.json"
    progress = json.loads(progress_path.read_text()) if progress_path.exists() else {}
    demo_keys = {}
    for k, demos in (progress.get("demo_keys") or {}).items():
        kind, typ = k.split("|", 1)
        demo_keys[(kind, typ)] = demos

    docs_by_key: dict[tuple[str, str], dict[str, str]] = {}
    slug_to_keys = {v: k for k, v in SLUG_MAP.items()}

    for pdf in DOCS.rglob("PilotFish-*-Reference*.pdf"):
        parts = pdf.relative_to(DOCS).parts
        if len(parts) < 2:
            continue
        kind = folder_kind(parts[0])
        if not kind:
            continue
        m = re.match(r"PilotFish-(.+)-Reference(?:-(.+))?$", pdf.stem)
        if not m:
            continue
        slug, ver_name = m.group(1), m.group(2)
        ver = parts[1] if re.match(r"^(XCS|\d{2}R\d|Custom)", parts[1]) else (ver_name or "XCS")
        if "Custom" in pdf.name:
            ver = "Custom"
        key = slug_to_keys.get(slug)
        if key and key[0] == kind:
            docs_by_key.setdefault(key, {})[ver] = str(pdf.relative_to(DOCS))
        else:
            # try kind-matched slug from SLUG_MAP values
            for (knd, typ), s in SLUG_MAP.items():
                if knd == kind and s == slug:
                    docs_by_key.setdefault((knd, typ), {})[ver] = str(pdf.relative_to(DOCS))
                    break

    # Guides that are not modules (SQL-/EDI-/CSV-XML) — skip for inventory %

    inv_unique = {(m["kind"], m["type"]) for m in inv["modules"]}
    inv_done = sum(1 for k in inv_unique if docs_by_key.get(k))
    inv_pct = round(100 * inv_done / len(inv_unique), 1) if inv_unique else 0.0

    listener_unique = {t for (k, t) in inv_unique if k == "Listener"}
    listener_done = sum(1 for t in listener_unique if docs_by_key.get(("Listener", t)))
    listener_pct = round(100 * listener_done / len(listener_unique), 1) if listener_unique else 0.0

    transport_unique = {t for (k, t) in inv_unique if k == "Transport"}
    # Include Sandbox custom OCI transport in transport tally when present in by_type later
    transport_done = sum(1 for t in transport_unique if docs_by_key.get(("Transport", t)))
    transport_pct = round(100 * transport_done / len(transport_unique), 1) if transport_unique else 0.0

    processor_unique = {t for (k, t) in inv_unique if k == "Processor"}
    processor_done = sum(1 for t in processor_unique if docs_by_key.get(("Processor", t)))
    processor_pct = round(100 * processor_done / len(processor_unique), 1) if processor_unique else 0.0

    sandbox_total = len(demo_keys) or int(progress.get("sandbox_unique") or 0)
    sandbox_done = sum(1 for k in demo_keys if docs_by_key.get(k)) if demo_keys else int(progress.get("sandbox_done") or 0)
    sandbox_pct = round(100 * sandbox_done / sandbox_total, 1) if sandbox_total else float(progress.get("sandbox_pct") or 0)

    war_versions = [w.name.replace("eip.war.hs.", "") for w in sorted(WAR_DIR.glob("eip.war.hs.*"))]
    columns = ["XCS"] + war_versions + ["Custom"]

    by_type = {}
    for m in inv["modules"]:
        by_type.setdefault((m["kind"], m["type"]), m)
    by_type.setdefault(
        ("Routing", "Conditional Node Router"),
        {"kind": "Routing", "type": "Conditional Node Router", "class": "ConditionalNodeRoutingModule"},
    )
    by_type.setdefault(
        ("Transport", "OciObjectStorageTransport"),
        {"kind": "Transport", "type": "OciObjectStorageTransport", "class": "OciObjectStorageTransport"},
    )

    lines: list[str] = []
    a = lines.append
    a("---")
    a('title: "PilotFish Module Documentation Tracker"')
    a('author: "PilotFish Documentation Project"')
    a('date: "August 4, 2026"')
    a('geometry: "margin=0.45in,landscape"')
    a("fontsize: 8pt")
    a("header-includes:")
    a("- \\setlength{\\tabcolsep}{2.5pt}")
    a("- \\renewcommand{\\arraystretch}{1.15}")
    a("---")
    a("")
    a("# PilotFish module documentation tracker")
    a("")
    a("## Completion at a glance")
    a("")
    a("| Metric | Value |")
    a("|--------|-------|")
    a(f"| **Overall catalog complete (26R1.11 UI types)** | **{inv_pct}%** ({inv_done} of {len(inv_unique)}) |")
    a(f"| **Listeners complete** | **{listener_pct}%** ({listener_done} of {len(listener_unique)}) |")
    a(f"| **Transports complete** | **{transport_pct}%** ({transport_done} of {len(transport_unique)}) |")
    a(f"| **Processors complete** | **{processor_pct}%** ({processor_done} of {len(processor_unique)}) |")
    a(f"| **Sandbox demo modules complete** | **{sandbox_pct}%** ({sandbox_done} of {sandbox_total}) |")
    a("")
    a("Master list from **`eip.war.hs.26R1.11`**. Priority demos: `PilotFish Sandbox/Clients/Demos/`.")
    a("")
    a("### How to read the matrix")
    a("")
    a("| Symbol | Meaning |")
    a("|--------|---------|")
    a("| **Y** (version cols) | Deep-dive PDF exists for that **kind + version** |")
    a("| **Y** (D col) | Used in at least one Sandbox demo route |")
    a("| *(blank)* | Not generated yet |")
    a("")
    a("- **XCS** -- Git/XCS · **22R1.211 ... 26R1.11** -- WAR · **Custom** -- Sandbox custom")
    a("- Class names soft-wrap at CamelCase boundaries so they do not overlap the **D** column.")
    a("")
    a(
        f"**Inventory date:** August 4, 2026  "
    )
    a(
        f"**Counts:** {sum(1 for k in by_type if k[0]=='Listener')} listeners · "
        f"{sum(1 for k in by_type if k[0]=='Processor')} processors · "
        f"{sum(1 for k in by_type if k[0]=='Transport')} transports · "
        f"{sum(1 for k in by_type if k[0]=='Routing')} routing"
    )
    a("")
    a("### PDFs generated so far")
    a("")
    a("| Module (UI type) | Kind | Versions | Sandbox demos |")
    a("|-----------------|------|----------|---------------|")
    for (kind, typ), vers in sorted(docs_by_key.items(), key=lambda x: (x[0][0], x[0][1].lower())):
        demos = ", ".join(demo_keys.get((kind, typ), [])) or "--"
        a(f"| {typ} | {kind} | {', '.join(sorted(vers.keys()))} | {demos} |")
    a("")
    a("\\newpage")
    a("")

    def break_ident(name: str) -> str:
        """Soft-hyphen CamelCase (helps when columns can wrap)."""
        return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "\u00ad", name)

    def fit_class(name: str, limit: int = 20) -> str:
        """Landscape matrix uses non-wrapping columns; keep Class short."""
        if len(name) <= limit:
            return break_ident(name)
        # Prefer cutting before common suffixes when possible
        for suf in ("Transport", "Listener", "Processor", "Module"):
            if name.endswith(suf) and len(name) - len(suf) + 1 <= limit:
                return break_ident(name[: -len(suf)] + "…")
        return break_ident(name[: limit - 1] + "…")

    def emit_table(kind: str) -> None:
        a(f"# {kind}s")
        a("")
        a("**D** = Sandbox demo. **Y** in a version column = PDF present. Long class names are abbreviated with …")
        a("")
        # Narrow markers only — word "Demo" overlapped long class names in LaTeX landscape tables.
        a("| UI type | Class | D | " + " | ".join(columns) + " |")
        a("|" + "|".join(["---"] * (3 + len(columns))) + "|")
        rows = [(t, m) for (k, t), m in by_type.items() if k == kind]
        for typ, m in sorted(rows, key=lambda x: x[0].lower()):
            docs = docs_by_key.get((kind, typ), {})
            demo = "Y" if (kind, typ) in demo_keys else ""
            cells = ["Y" if ver in docs else "" for ver in columns]
            cls = fit_class(str(m.get("class", "?")))
            ui = fit_class(typ.replace("|", "\\|"), limit=28)
            a(f"| {ui} | {cls} | {demo} | " + " | ".join(cells) + " |")
        a("")
        a("\\newpage")
        a("")

    for kind in ["Listener", "Processor", "Transport", "Routing"]:
        emit_table(kind)

    a("# Notes")
    a("")
    a("1. Family completion (Listeners / Transports / Processors) is tracked separately on page 1.")
    a("2. Dialect guides (SQL / CSV / API XL / EDI / HL7 XML) are not module rows; in docs-search they appear under **Transformations**.")
    a("3. Conditional Node Router is under `Documents/Routing/`. OCI transport is Custom.")
    a("4. Artifacts: `module-inventory-26R1.11.json`, `tracker-progress.json`.")
    a("")
    a("*Updated August 4, 2026.*")
    a("")

    (OUT / "PilotFish-Module-Documentation-Tracker.md").write_text("\n".join(lines), encoding="utf-8")
    progress.update(
        {
            "inventory_done": inv_done,
            "inventory_unique": len(inv_unique),
            "inventory_pct": inv_pct,
            "listener_done": listener_done,
            "listener_unique": len(listener_unique),
            "listener_pct": listener_pct,
            "transport_done": transport_done,
            "transport_unique": len(transport_unique),
            "transport_pct": transport_pct,
            "processor_done": processor_done,
            "processor_unique": len(processor_unique),
            "processor_pct": processor_pct,
            "sandbox_done": sandbox_done,
            "sandbox_unique": sandbox_total,
            "sandbox_pct": sandbox_pct,
            "docs_by_key": {f"{k}|{t}": v for (k, t), v in docs_by_key.items()},
        }
    )
    progress_path.write_text(json.dumps(progress, indent=2), encoding="utf-8")
    print(
        f"Overall {inv_pct}% | Listeners {listener_pct}% ({listener_done}/{len(listener_unique)}) | "
        f"Transports {transport_pct}% ({transport_done}/{len(transport_unique)}) | "
        f"Processors {processor_pct}% ({processor_done}/{len(processor_unique)}) | "
        f"Sandbox {sandbox_pct}%"
    )
    print(f"Docs keys: {len(docs_by_key)}")


if __name__ == "__main__":
    main()
