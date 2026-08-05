#!/usr/bin/env python3
"""Generate deep-dive MD + overview PNG for all 26 batch-1 processors."""
import os, json, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "Documents", "Processors", "26R1.11")
IMG_DIR = os.path.join(BASE, "Documents", "_shared", "overview-images")
os.makedirs(DOCS, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)

DATE = "August 4, 2026"

def make_png(slug, label):
    """Simple box-and-arrow overview diagram."""
    kebab = slug.lower().replace(" ", "-")
    path = os.path.join(IMG_DIR, f"overview-{kebab}.png")
    if os.path.exists(path):
        return path
    W, H = 720, 220
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        sfont = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
    except Exception:
        font = ImageFont.load_default()
        sfont = font
    d.rounded_rectangle([30, 60, 200, 160], radius=10, outline="#2563EB", width=2)
    d.text((55, 100), "Transaction\n   Data", fill="#1E3A5F", font=sfont)
    d.rounded_rectangle([270, 40, 500, 180], radius=12, outline="#2563EB", width=3, fill="#EFF6FF")
    lines = textwrap.wrap(label, width=16)
    y = 80 if len(lines) <= 2 else 70
    for line in lines:
        d.text((290, y), line, fill="#1E3A5F", font=font)
        y += 22
    d.rounded_rectangle([560, 60, 690, 160], radius=10, outline="#2563EB", width=2)
    d.text((580, 100), "Output\nStream", fill="#1E3A5F", font=sfont)
    d.line([200, 110, 270, 110], fill="#2563EB", width=2)
    d.polygon([(260, 105), (270, 110), (260, 115)], fill="#2563EB")
    d.line([500, 110, 560, 110], fill="#2563EB", width=2)
    d.polygon([(550, 105), (560, 110), (550, 115)], fill="#2563EB")
    img.save(path)
    return path


# ---- document data for all 26 processors ----

PROCESSORS = [
{
"slug": "Compression-ZIP",
"ui_type": "Compression (ZIP)",
"class_name": "ZipProcessor",
"fqcn": "com.pilotfish.eip.modules.archive.ZipProcessor",
"jar": "xcs-modules-archive-1.0.1.jar",
"categories": "COMPRESSION",
"glance": "This step **compresses** the transaction data stream into a ZIP archive containing a single entry. You specify the filename (and optional extension) for the entry inside the archive. An optional password enables ZIP-standard encryption.",
"bullets": [
"**Wraps** the current data stream into a single-entry ZIP file.",
"**Names** the archive entry from configured File Name + Extension fields.",
"**Encrypts** with ZIP-standard encryption when a password is provided (via zip4j).",
"**Replaces** the transaction stream with the compressed bytes."
],
"conceptual": """\
Transaction Data Stream
        |
        v
  Compression (ZIP) Processor
        |
        +-- no password -> java.util.zip.ZipOutputStream
        +-- password    -> zip4j ZipOutputStream (ZIP_STANDARD encryption)
        |
        v
  ZIP archive bytes -> setDataStream\
""",
"behavior": """\
1. Read configured **ZIP File Password**; decide encrypted vs plain path.
2. Create `ByteArrayOutputStream` as target buffer.
3. **Plain path**: create `java.util.zip.ZipOutputStream`, put a `ZipEntry` named from
   File Name (+ "." + File Extension if non-empty), copy data stream, close entry.
4. **Encrypted path**: create zip4j `ZipOutputStream` with password char array;
   set `CompressionMethod.DEFLATE`, `CompressionLevel.NORMAL`, `EncryptionMethod.ZIP_STANDARD`;
   put next entry, copy data, close entry.
5. `data.setDataStream(new ByteArrayInputStream(bos.toByteArray()))`.
6. Return `data`. Streams closed in finally block.\
""",
"options": [
("File Name In Archive", "fileNameTag", "String", "empty", "yes", "Name of the single file inside the ZIP (without extension)."),
("File Extension In Archive", "fileExtensionTag", "String", "empty", "no", "If non-empty, appended as `.{ext}` to the archive entry name."),
("ZIP File Password", "ZipPassword", "Password", "empty", "no", "When set, enables zip4j encrypted output with ZIP_STANDARD encryption."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Entire stream buffered** -- both paths use `ByteArrayOutputStream`, so very large payloads consume heap.",
"**Single entry only** -- always produces a one-file archive.",
"**Encryption method is fixed** -- always `ZIP_STANDARD`; AES not selectable.",
"**Empty password treated as no password** -- `StringUtil.isEmpty` check.",
],
"recs": [
("Large files", "Monitor heap; consider streaming alternatives for multi-GB payloads"),
("Security", "ZIP_STANDARD encryption is weak; use transport-level TLS for sensitive data"),
("Multi-file archives", "Use ZIPArchiveCompressionProcessor instead"),
],
},
{
"slug": "Content-Wrapping",
"ui_type": "Content Wrapping",
"class_name": "ContentWrappingProcessor",
"fqcn": "com.pilotfish.eip.modules.other.ContentWrappingProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "MISC",
"glance": "This step **wraps** the current transaction body inside a new XML root element. If the body is valid XML it becomes a child element; if it is plain text it becomes the text content of the wrapper.",
"bullets": [
"**Creates** a new XML document with a configurable root element name.",
"**Parses** the body as XML -- if successful, imports it as a child node with `isXML=\"true\"`.",
"**Falls back** to text content with `isXML=\"false\"` when parsing fails.",
"**Replaces** the transaction stream with the wrapped XML."
],
"conceptual": """\
Transaction Data (XML or text)
        |
        v
  Content Wrapping Processor
        |
        +-- XML body  -> <RootElement isXML="true"><original/></RootElement>
        +-- text body -> <RootElement isXML="false">plain text</RootElement>
        |
        v
  Wrapped XML stream -> setDataStream\
""",
"behavior": """\
1. Copy transaction data stream into EIP cache.
2. Create a new empty DOM `Document`.
3. Create root element using configured **Root Element Name**.
4. Attempt to parse cached content as XML.
   - **Success**: import parsed document element as deep child of root; set `isXML="true"`.
   - **Failure**: read cached content as string; set as text content of root; set `isXML="false"`.
5. Serialize the new DOM to a fresh cache via `TransformerFactory`.
6. `data.setDataStream(newCache.getInputStream())`.
7. Return `data`.\
""",
"options": [
("Root Element Name", "ElementName", "String", "XCSData", "yes", "The tag name for the wrapping root element."),
],
"attrs": "None written by this processor.",
"quirks": [
"**isXML attribute** -- always set on the root element; downstream XSLT can branch on it.",
"**Namespace-aware parsing** -- `DocumentBuilderFactory.setNamespaceAware(true)` used.",
"**Full DOM in memory** -- large payloads consume heap during parse + serialize.",
],
"recs": [
("Non-XML wrapping", "Body is stored as CDATA-like text content; special chars are escaped by serializer"),
("Large payloads", "Consider XSLT-based wrapping for streaming approach"),
],
},
{
"slug": "Counter",
"ui_type": "Counter",
"class_name": "CounterProcessor",
"fqcn": "com.pilotfish.eip.modules.other.CounterProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "MISC",
"glance": "This step **manipulates thread-safe counters** scoped to a route, interface, or the entire server. Use it to count transactions, assign sequence numbers, or read a running tally into a transaction attribute.",
"bullets": [
"**Increment / Decrement / Set Value / Get** actions on named `AtomicLong` counters.",
"**Scoped** to GLOBAL, INTERFACE, or ROUTE level.",
"**Thread-safe** -- all operations synchronized on a shared static map.",
"**Auto-creates** a counter if `Create counter if not found` is enabled."
],
"conceptual": """\
Transaction arrives
        |
        v
  Counter Processor  (synchronized)
        |
        +-- Increment / Decrement -> counter.getAndIncrement/Decrement
        +-- Set Value             -> counter.set(newValue)
        +-- Get And Populate      -> setAttribute(attrName, counter.get())
        |
        v
  Route continues (data unchanged)\
""",
"behavior": """\
1. Acquire **synchronized lock** on static `countersMap`.
2. Resolve **Counter Name** and **Scope** (GLOBAL / INTERFACE / ROUTE).
3. Derive scoped ID: GLOBAL -> literal `"GLOBAL"`, INTERFACE -> parent context URI, ROUTE -> route URI.
4. Look up or create `AtomicLong` counter in the nested map structure.
   - If counter not found and **Create counter if not found** is false -> `EIPException`.
5. Execute configured **Action**:
   - `Increment` -> `counter.getAndIncrement()`
   - `Decrement` -> `counter.getAndDecrement()`
   - `Set Value` -> `counter.set(intValue)` (requires New Value)
   - `Get And Populate Txn Attribute` -> `setAttribute(attrName, counter.get())`
6. Return `data` (stream unchanged).\
""",
"options": [
("Scope", "Scope", "Multiple choice", "ROUTE", "yes", "Counter visibility: GLOBAL, INTERFACE, or ROUTE."),
("Counter Name", "CounterName", "String", "count", "no", "Identifies the counter within the selected scope."),
("Action", "Action", "Multiple choice", "Increment", "yes", "Operation: Increment, Decrement, Set Value, Get And Populate Txn Attribute."),
("New Value", "CounterValue", "String", "empty", "yes", "Value for Set Value action. Visible only when Action = Set Value."),
("Attribute Name", "AttributeName", "String", "empty", "yes", "Transaction attribute name for Get action. Visible only when Action = Get And Populate Txn Attribute."),
("Create counter if not found", "CreateCounter", "Boolean", "true", "no", "Auto-create and initialize counter to 0 if missing."),
],
"attrs": "Attribute set by **Get And Populate Txn Attribute** action: user-specified name, value is `Long`.",
"quirks": [
"**Static map** -- counters persist for the JVM lifetime; no reset on route redeploy unless JVM restarts.",
"**Synchronized block** -- high-contention routes may bottleneck on the single lock.",
"**Integer parse for Set Value** -- uses `getIntValue` with default -1; non-numeric throws.",
"**Scope ID derivation** -- INTERFACE uses parent context URI, not interface name.",
],
"recs": [
("Sequence numbers", "Use ROUTE scope + Increment + Get And Populate to assign unique IDs per transaction"),
("Monitoring", "Use GLOBAL scope with Get action to expose cross-route totals"),
("Reset on deploy", "Use Set Value action in an initialization route if counters must start at a known value"),
],
},
{
"slug": "DICOM-Operation",
"ui_type": "DICOM Operation",
"class_name": "DICOMOperationProcessor",
"fqcn": "com.pilotfish.eip.modules.dicom.DICOMOperationProcessor",
"jar": "xcs-modules-dicom-1.0.1.jar",
"categories": "SPECIAL_PROTOCOL, WEB_SERVICE",
"glance": "This step **executes DICOM network operations** (C-STORE, C-FIND, C-MOVE, C-GET) against a remote PACS or modality. It connects as an SCU, sends the configured DIMSE command, and returns response XML on the transaction stream.",
"bullets": [
"**C-STORE** sends a DICOM object from the transaction stream to a remote AE.",
"**C-FIND** queries a remote AE using Patient Root, Study Root, or Composite Root models.",
"**C-MOVE** instructs a remote AE to send objects to a specified destination AET.",
"**C-GET** retrieves objects directly, accepting them via an inline C-STORE SCP.",
"**Outputs** structured XML with response status, datasets, and retrieved instances."
],
"conceptual": """\
Transaction Data (DICOM binary or XML query)
        |
        v
  DICOM Operation Processor
        |
        +-- C-STORE -> send object, get status
        +-- C-FIND  -> query, collect response datasets
        +-- C-MOVE  -> instruct move, track progress
        +-- C-GET   -> retrieve objects via sub-SCP
        |
        v
  Response XML on stream + status attributes\
""",
"behavior": """\
1. Read configured **Operation** (C-STORE, C-FIND, C-MOVE, C-GET).
2. **C-STORE**: parse DICOM payload from stream, extract SOP Class/Instance/Transfer Syntax UIDs,
   open association, send via `association.cstore()`, collect response.
3. **C-FIND/C-MOVE/C-GET**: parse request dataset (binary DICOM or legacy XML),
   resolve information model UID from configured model + operation, open association.
   - C-FIND: `association.cfind()` with max results.
   - C-MOVE: `association.cmove()` with destination AET.
   - C-GET: configure inline storage SCP, `association.cget()`, collect stored instances.
4. Build operation XML with response status, datasets, and instance details.
5. Set response XML as transaction stream (for query ops) and as attribute.
6. Set status attributes (`finalStatus`, `finalStatusText`, `responseCount`, `retrievedInstanceCount`).
7. Release association, unbind connections, shutdown executors.\
""",
"options": [
("Operation", "Operation", "Multiple choice", "C-STORE", "yes", "DIMSE operation: C-STORE, C-FIND, C-MOVE, C-GET."),
("Remote Host", "RemoteHost", "String", "empty", "yes", "DNS name or IP of the remote DICOM AE."),
("Remote Port", "RemotePort", "Integer", "104", "yes", "TCP port of the remote DICOM AE (1-65535)."),
("Called AET", "CalledAET", "String", "empty", "yes", "AE title of the remote endpoint."),
("Calling AET", "CallingAET", "String", "XCS", "yes", "Local AE title presented by this processor."),
("Information Model", "QueryModel", "Multiple choice", "Study Root", "no", "Query/Retrieve model: Patient Root, Study Root, Composite Root. Visible for C-FIND/C-MOVE/C-GET."),
("Move Destination AET", "MoveDestinationAET", "String", "empty", "yes", "Destination AE for C-MOVE. Visible only for C-MOVE."),
("Storage SOP Class UIDs", "StorageSOPClasses", "String", "empty", "yes", "Comma-separated SOP Class UIDs to accept for C-GET. Visible only for C-GET."),
("Transfer Syntax UIDs", "TransferSyntaxes", "String", "1.2.840.10008.1.2.1,1.2.840.10008.1.2", "no", "Comma-separated transfer syntax UIDs to negotiate."),
("Connect Timeout (ms)", "ConnectTimeoutMs", "Integer", "30000", "no", "Socket connect timeout."),
("Response Timeout (ms)", "ResponseTimeoutMs", "Integer", "30000", "no", "DIMSE response timeout."),
("Retrieve Timeout (ms)", "RetrieveTimeoutMs", "Integer", "30000", "no", "Retrieve timeout for C-MOVE/C-GET."),
("Send Timeout (ms)", "SendTimeoutMs", "Integer", "30000", "no", "DIMSE send timeout."),
("Include Response Datasets", "IncludeResponseDatasets", "Boolean", "true", "no", "Serialize response/retrieved datasets into output XML."),
],
"attrs": """\
| Attribute key | Type | Description |
|---------------|------|-------------|
| `com.pilotfish.dicom.operation.responseXml` | String | Full operation response XML |
| `com.pilotfish.dicom.operation.finalStatus` | int | DIMSE final status code |
| `com.pilotfish.dicom.operation.finalStatusText` | String | Human-readable status |
| `com.pilotfish.dicom.operation.responseCount` | int | Number of DIMSE responses |
| `com.pilotfish.dicom.operation.retrievedInstanceCount` | int | Instances retrieved (C-GET) |\
""",
"quirks": [
"**Per-invocation device** -- creates a new dcm4che Device per transaction; no connection pooling.",
"**Inline SCP for C-GET** -- starts a temporary C-STORE SCP to receive retrieved objects.",
"**Legacy XML transform** -- uses an embedded XSLT to convert NativeDicomModel to legacy format.",
"**Composite Root** -- not valid for C-FIND; throws EIPException.",
"**Association cleanup** -- releases, aborts on failure, then shuts down executor services.",
],
"recs": [
("PACS queries", "Use C-FIND with Study Root for most clinical queries"),
("Image routing", "C-MOVE to a configured destination AET is typical for PACS-to-viewer workflows"),
("Timeouts", "Increase Retrieve Timeout for large study retrievals"),
("Debugging", "Enable Include Response Datasets to inspect returned attributes"),
],
},
{
"slug": "DOC-Text-Extractor",
"ui_type": "DOC Text Extractor",
"class_name": "DOCToTextProcessor",
"fqcn": "com.pilotfish.eip.modules.transform.DOCToTextProcessor",
"jar": "xcs-modules-transform-1.0.1.jar",
"categories": "FORMAT_CONVERSION",
"glance": "This step **extracts plain text** from a Microsoft Word `.doc` file (legacy binary format). The extracted text replaces the transaction stream.",
"bullets": [
"**Reads** binary `.doc` (Word 97-2003) format using Apache POI `WordExtractor`.",
"**Supports** Word 6 / Word 95 format via `Word6Extractor` toggle.",
"**Replaces** the transaction data stream with the extracted text.",
"**Does not** handle `.docx` (OOXML) -- use a different processor for that."
],
"conceptual": """\
.doc binary stream
        |
        v
  DOC Text Extractor
        |
        +-- Word 97+ -> WordExtractor.getText()
        +-- Word 6/95 -> Word6Extractor.getText()
        |
        v
  Plain text stream\
""",
"behavior": """\
1. Check **Expect Word 6 / Word 95 Input** flag.
2. If true: create `Word6Extractor` from data stream, call `getText()`.
3. If false: create `WordExtractor` from data stream, call `getText()`.
4. `data.setDataStream(new StringInputStream(result))`.
5. Return `data`.\
""",
"options": [
("Expect Word 6 / Word 95 Input", "EXPECT_WORD_6", "Boolean", "false", "no", "Use Word6Extractor instead of WordExtractor for older .doc formats."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Binary .doc only** -- .docx (OOXML/ZIP-based) will fail with POI exceptions.",
"**getText() extracts all text** -- formatting, images, and tables are lost.",
"**Stream not closed explicitly** -- relies on GC to close the POI extractor.",
],
"recs": [
("DOCX files", "Use an XSLT or dedicated OOXML processor for .docx"),
("Legacy documents", "Enable Word 6 toggle for files from Word 6.0 or Word 95"),
("Encoding", "Output is a Java String wrapped in StringInputStream; default platform encoding"),
],
},
{
"slug": "Database-Metadata-Listing",
"ui_type": "Database Metadata Listing",
"class_name": "DatabaseMetadataListingProcessor",
"fqcn": "com.pilotfish.eip.modules.db.DatabaseMetadataListingProcessor",
"jar": "xcs-modules-db-1.0.1.jar",
"categories": "DATABASE",
"glance": "This step **connects to a database** via JDBC and produces an **XML listing of all tables**, their columns (name, type, size), and foreign key relationships. The XML replaces the transaction stream.",
"bullets": [
"**Connects** using configured JDBC URL, driver, username, and password.",
"**Queries** `DatabaseMetaData.getTables()` for all table metadata.",
"**Lists** columns with name, type, and size for each table.",
"**Includes** foreign key relationships via `getImportedKeys()`.",
"**Outputs** structured `<DatabaseMetadata>` XML on the transaction stream."
],
"conceptual": """\
JDBC Connection
        |
        v
  Database Metadata Listing Processor
        |
        +-- getTables(%) -> for each table:
        |     +-- getImportedKeys() -> <ForeignKeys>
        |     +-- getColumns(%)     -> <Columns>
        |
        v
  <DatabaseMetadata> XML on stream\
""",
"behavior": """\
1. Load JDBC driver via `Class.forName(driver)`.
2. Open connection via `DriverManager.getConnection(url, user, pass)`.
3. Get `DatabaseMetaData` from connection.
4. Iterate `getTables(null, null, "%", null)`:
   - For each table, emit `<Table name="...">`.
   - Query `getImportedKeys()` -> emit `<ForeignKey fkColumn/refTable/refCol>`.
   - Query `getColumns(null, null, tableName, "%")` -> emit `<Column name/type/size>`.
5. Close connection in finally block.
6. Convert XML string to UTF-8 bytes, set as transaction stream.
7. Return `data`.\
""",
"options": [
("JDBC URL", "JDBC_URL", "String", "empty", "yes", "JDBC connection URL."),
("JDBC Driver", "JDBC_DRIVER", "JDBCDriver", "empty", "yes", "Fully qualified JDBC driver class name."),
("Username", "JDBC_USER", "String", "empty", "yes", "Database login username."),
("Password", "JDBC_PASS", "Password", "empty", "no", "Database login password."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Scans all tables** -- `getTables(null, null, \"%\", null)` returns system tables too on some DBMS.",
"**XML escaping** -- uses `StringEscapeUtils.escapeXml()` for table/column names.",
"**Connection not pooled** -- opens and closes a fresh JDBC connection each invocation.",
"**Close errors logged** -- `SQLException` on close is logged at error but not rethrown.",
],
"recs": [
("Scope control", "Use schema-filtered queries if you need only application tables"),
("Sensitive data", "Use encrypted password field; avoid hardcoding credentials"),
("Performance", "Cache results for large databases; metadata queries can be slow"),
],
},
{
"slug": "Database-Query-Processor",
"ui_type": "Database Query Processor",
"class_name": "DatabaseQueryProcessor",
"fqcn": "com.pilotfish.eip.modules.db.DatabaseQueryProcessor",
"jar": "xcs-modules-db-1.0.1.jar",
"categories": "DATABASE",
"glance": "This step **executes a SQL query** against a database and stores the **first column of the first row** into a transaction attribute. Optionally throws an exception if the query returns results (exception-condition mode) or defaults to a fallback value on error.",
"bullets": [
"**Executes** a parameterized `PreparedStatement` query.",
"**Stores** the first result value into a named transaction attribute.",
"**Supports** String, Clob, and InputStream return types.",
"**Default Value** fallback on errors or empty results.",
"**Exception Condition** mode throws when a result IS found."
],
"conceptual": """\
SQL Query + Parameters
        |
        v
  Database Query Processor
        |
        +-- result found   -> setAttribute(attrName, value)
        +-- no result      -> use Default Value or no-op
        +-- exception mode -> throw if result exists
        |
        v
  Transaction continues (stream unchanged)\
""",
"behavior": """\
1. Parse **Parameters** table into key-value pairs via `TableConfigurationItem`.
2. Open JDBC connection using configured driver/URL/credentials.
3. Create `PreparedStatement` with configured **Query**; bind parameters positionally.
4. Execute query, advance to first row.
5. Read first column as String:
   - **String**: store directly as attribute.
   - **Clob**: copy ASCII stream to cache, store cache InputStream.
   - **InputStream**: copy to cache, store cache InputStream.
6. If **Is Exception Condition** is true and result found -> throw `EIPException`.
7. On error: if **Default Value** is set, store it as attribute; otherwise throw.
8. Return `data` (stream unchanged).\
""",
"options": [
("Query", "DatabaseQuery", "String", "empty", "yes", "SQL query to execute (supports ? placeholders)."),
("Attribute Name", "TransactionAttribute", "String", "empty", "yes", "Transaction attribute to store the query result in."),
("Parameters", "Parameters", "Table (ID/Parameter)", "empty", "no", "Ordered parameter values bound to ? placeholders."),
("User name", "UserName", "String", "empty", "no", "Database username."),
("Password", "Password", "Password", "empty", "no", "Database password."),
("JDBC driver", "JdbcDriver", "JDBCDriver", "empty", "yes", "JDBC driver class."),
("JDBC URL", "JdbcURL", "String", "empty", "yes", "JDBC connection URL."),
("Default Value", "Default", "String", "empty", "no", "Fallback value when query fails or returns nothing."),
("Is Exception Condition", "IsExceptionCondition", "Boolean", "false", "no", "Throw exception when query returns a result (Advanced tab)."),
],
"attrs": "User-configured attribute name receives the query result (String, or InputStream for Clob/stream types).",
"quirks": [
"**First column only** -- `RS.getString(1)` always reads column 1 of row 1.",
"**No multi-row support** -- only first row is read; subsequent rows ignored.",
"**Connection not closed explicitly** -- connection close relies on GC after method exit (potential leak).",
"**Exception-condition dual path** -- throws even if Default Value is set when exception mode is on.",
"**Clob branch uses type check** -- `response instanceof Clob` checked after `getString()` which may not return Clob.",
],
"recs": [
("Lookups", "Ideal for single-value lookups like config flags or sequence numbers"),
("Multi-row results", "Use Database SQL Processor for full result set XML"),
("Connection pooling", "Use DataSource-based connection in production for better resource management"),
],
},
{
"slug": "Debug-Processor",
"ui_type": "Debug Processor",
"class_name": "DebugProcessor",
"fqcn": "com.pilotfish.eip.modules.other.DebugProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "MISC",
"glance": "This step **dumps the transaction** -- its content, attributes, and environment properties -- to an XML file on disk. The transaction stream is **not modified**; it passes through unchanged after the snapshot is written.",
"bullets": [
"**Writes** an XML debug file containing transaction ID, content, attributes, and properties.",
"**Auto-creates** the target directory if it does not exist.",
"**File name** is `{originatingTxnID}.{txnID}.xml`.",
"**Stream preserved** -- data is cached and restored after writing."
],
"conceptual": """\
Transaction Data
        |
        v
  Debug Processor
        |
        +-- cache stream -> write XML to disk
        |     <Debug>
        |       <Content>...</Content>
        |       <Attributes>...</Attributes>
        |       <Properties>...</Properties>
        |     </Debug>
        |
        +-- restore stream from cache
        |
        v
  Route continues unchanged\
""",
"behavior": """\
1. Copy data stream to EIP cache (preserves original for pass-through).
2. Set data stream to cache input stream.
3. Resolve **Target Directory**; create directories if missing (`mkdirs()`).
4. Create file `{originatingTransactionID}.{transactionID}.xml`.
5. Write `<Debug>` XML: originating ID, transaction ID, content (from cache), all attributes, all environment properties.
6. Environment properties gathered from listener context + `EnvironmentConfigReader`.
7. Close writer.
8. Return `data` (stream from cache).\
""",
"options": [
("Target Directory", "TargetDirectory", "String", "empty", "no", "Directory where debug XML files are written. Created if absent."),
],
"attrs": "None written; reads all existing attributes for output.",
"quirks": [
"**UTF-8 reader** -- content read as UTF-8; binary data may produce invalid XML.",
"**No XML escaping** -- attribute values and content written raw; special chars may break XML well-formedness.",
"**Property access** -- silently catches errors from listener context access.",
"**File per transaction** -- high-volume routes produce many files; monitor disk usage.",
],
"recs": [
("Development only", "Disable or conditionally execute in production to avoid disk/IO overhead"),
("Binary data", "Content written as-is; XML may be malformed for binary streams"),
("Cleanup", "Implement scheduled cleanup of debug output directory"),
],
},
{
"slug": "Decompression-ZIP",
"ui_type": "Decompression (ZIP)",
"class_name": "UnzipProcessor",
"fqcn": "com.pilotfish.eip.modules.archive.UnzipProcessor",
"jar": "xcs-modules-archive-1.0.1.jar",
"categories": "COMPRESSION",
"glance": "This step **decompresses a ZIP archive** and concatenates all file entries into a single output stream. Supports password-protected ZIP files via zip4j.",
"bullets": [
"**Reads** the ZIP archive from the transaction data stream.",
"**Concatenates** all non-directory entries into one output byte array.",
"**Supports** password-protected ZIPs via zip4j when a password is configured.",
"**Replaces** the transaction stream with the decompressed content."
],
"conceptual": """\
ZIP archive stream
        |
        v
  Decompression (ZIP) Processor
        |
        +-- no password -> java.util.zip.ZipInputStream
        +-- password    -> zip4j ZipFile (temp file on disk)
        |
        +-- concatenate all entries
        |
        v
  Decompressed bytes -> setDataStream\
""",
"behavior": """\
1. Read **ZIP File Password**; decide plain vs encrypted path.
2. **Plain path**: create `ZipInputStream`, iterate entries, read all bytes into `ByteArrayOutputStream`, set as stream.
3. **Encrypted path**: copy stream to EIP file cache (temp file), create zip4j `ZipFile`,
   set password if encrypted, iterate `FileHeaders` (skip directories),
   read each entry into output buffer, delete temp file, set as stream.
4. Return `data`. Streams and temp files cleaned up in finally blocks.\
""",
"options": [
("ZIP File Password", "ZipPassword", "Password", "empty", "no", "Password for encrypted ZIP archives. When empty, standard java.util.zip is used."),
],
"attrs": "None written by this processor.",
"quirks": [
"**All entries concatenated** -- multi-file ZIPs produce a single merged stream with no delimiters.",
"**Encrypted path uses temp file** -- zip4j requires a File object; data written to EIP file cache first.",
"**Byte-by-byte read** -- `zin.read()` one byte at a time (slow for large archives).",
"**Temp file cleanup** -- deleted in finally block; on crash, orphan temp files may remain.",
"**cloneAndCloseFileInputStream** -- inherited helper clones FileInputStream to cache before reading.",
],
"recs": [
("Single-file archives", "Best suited for ZIPs containing exactly one file"),
("Multi-file archives", "Use UnzipForkingModule to fork each entry into a separate transaction"),
("Large archives", "Monitor memory; entire decompressed content buffered in ByteArrayOutputStream"),
],
},
{
"slug": "Directory-Concatenation",
"ui_type": "Directory Concatenation",
"class_name": "DirectoryConcatenationProcessor",
"fqcn": "com.pilotfish.eip.modules.file.DirectoryConcatenationProcessor",
"jar": "xcs-modules-file-1.0.1.jar",
"categories": "FILES",
"glance": "This step **merges an XML file from disk** with the current transaction XML into a single combined XML document. Both the transaction body and the file must be valid XML.",
"bullets": [
"**Reads** a specified file from a directory path.",
"**Combines** the file's XML with the transaction's XML using `CombinedDocumentBuilder`.",
"**Requires** both inputs to be valid XML documents.",
"**Replaces** the transaction stream with the merged XML."
],
"conceptual": """\
Transaction XML + File XML from disk
        |
        v
  Directory Concatenation Processor
        |
        +-- CombinedDocumentBuilder
        |     addDocument(transactionStream)
        |     addDocument(fileStream)
        |
        v
  Merged XML document -> setDataStream\
""",
"behavior": """\
1. Resolve **Directory Path** (parsed for expressions); ensure trailing slash.
2. Resolve **File name** (parsed for expressions).
3. Validate file exists, is readable, and is writable (writable check is legacy).
4. Create `CombinedDocumentBuilder`; add transaction stream, then file stream.
5. Get combined `Document`; serialize via `Transformer` to `StringWriter`.
6. `data.setDataStream(new ByteArrayInputStream(writer.toString().getBytes()))`.
7. Return `data`.\
""",
"options": [
("Directory Path", "DCPPath", "String", "C:/", "yes", "Directory containing the file to concatenate."),
("File name", "DCPFileName", "String", "empty", "yes", "Name of the XML file to merge with the transaction."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Both must be XML** -- non-XML inputs cause parse exceptions.",
"**Writable check** -- file is checked for write permission even though it is only read (legacy).",
"**Expression parsing** -- directory and filename support PilotFish expression resolution.",
"**Full DOM in memory** -- both documents loaded into DOM for combination.",
"**Static utility methods** -- `deleteFile` and `moveFile` are public static but unused by processData.",
],
"recs": [
("XML merging", "Ensure both documents have compatible schemas for downstream processing"),
("Dynamic paths", "Use PilotFish expressions in Directory Path and File name for runtime resolution"),
],
},
{
"slug": "Directory-Listing",
"ui_type": "Directory Listing",
"class_name": "DirectoryListingProcessor",
"fqcn": "com.pilotfish.eip.modules.file.DirectoryListingProcessor",
"jar": "xcs-modules-file-1.0.1.jar",
"categories": "FILES",
"glance": "This step **lists the files** in a directory and outputs the listing as formatted XML. Optionally recurses into subdirectories.",
"bullets": [
"**Scans** a configured directory for files.",
"**Optionally recurses** into subdirectories when enabled.",
"**Serializes** the listing to XML via JAXB (`DirectoryListing` model).",
"**Replaces** the transaction stream with the directory listing XML."
],
"conceptual": """\
Configured directory path
        |
        v
  Directory Listing Processor
        |
        +-- new DirectoryListing(dir, recursive)
        +-- JAXB marshal -> XML
        |
        v
  File listing XML -> setDataStream\
""",
"behavior": """\
1. Resolve **Directory** path via `manager.getFile()`.
2. Read **Recursive** boolean flag.
3. Create `DirectoryListing` model object with directory and recursive flag.
4. Marshal to XML via `JAXBContext` with formatted output enabled.
5. `data.setDataStream(new StringInputStream(xmlString))`.
6. Return `data`.\
""",
"options": [
("Directory", "Directory", "Path (directory)", "empty", "yes", "Directory to list files from."),
("Recursive", "Recursive", "Boolean", "false", "no", "When enabled, recursively lists files in subdirectories."),
],
"attrs": "None written by this processor.",
"quirks": [
"**JAXB serialization** -- output XML shape defined by `DirectoryListing` model class annotations.",
"**Formatted output** -- `jaxb.formatted.output` set to true for readable XML.",
"**No file filtering** -- lists all files; use downstream XSLT to filter if needed.",
],
"recs": [
("File inventory", "Use to discover files before batch processing with a forking listener"),
("Large directories", "Recursive listing on deep trees may be slow; consider targeted paths"),
],
},
{
"slug": "Duplication-Check",
"ui_type": "Duplication Check",
"class_name": "DuplicationCheckProcessor",
"fqcn": "com.pilotfish.eip.modules.other.DuplicationCheckProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "MISC",
"glance": "This step **detects duplicate transactions** by evaluating an expression and checking it against an in-memory table. Duplicates are marked via a transaction attribute, with optional exception throwing.",
"bullets": [
"**Evaluates** a configurable expression to produce a fingerprint for each transaction.",
"**Maintains** an in-memory `TreeMap` of previously seen fingerprints with timestamps.",
"**Expires** entries after a configurable TTL in milliseconds.",
"**Sets** `com.pilotfish.eip.IsDuplicateTransaction` to `\"true\"` or `\"false\"`."
],
"conceptual": """\
Transaction arrives
        |
        v
  Duplication Check Processor
        |
        +-- evaluate expression -> fingerprint
        +-- check duplicate table
        |     +-- found    -> attr = "true", optionally throw
        |     +-- not found -> attr = "false", add to table
        |
        v
  Route continues (stream unchanged)\
""",
"behavior": """\
1. Get current time; iterate duplicate table and remove entries older than **Expression Expiration** ms.
2. Evaluate **Evaluation Expression** to produce a string fingerprint.
3. If fingerprint exists in table:
   - Set `com.pilotfish.eip.IsDuplicateTransaction` = `"true"`.
   - If **Exception on Duplicate** is true -> throw `EIPException`.
   - Log duplicate detection at debug level.
4. If fingerprint not in table:
   - Set attribute to `"false"`.
   - Add fingerprint with current timestamp to table.
5. Return `data`.\
""",
"options": [
("Evaluation Expression", "EvaluationExpression", "String", "empty", "no", "Expression evaluated to produce a unique fingerprint per transaction."),
("Expression Expiration (ms)", "ExpressionExpiration", "Integer", "86400000", "no", "TTL in ms for entries in the duplicate table (default 24 hours)."),
("Exception on Duplicate", "ExceptionOnDuplicate", "Boolean", "false", "no", "Throw an exception when a duplicate is detected."),
],
"attrs": """\
| Attribute key | Type | Values |
|---------------|------|--------|
| `com.pilotfish.eip.IsDuplicateTransaction` | String | `"true"` or `"false"` |\
""",
"quirks": [
"**Instance-scoped table** -- each processor instance has its own `TreeMap`; not shared across routes.",
"**Not thread-safe** -- `TreeMap` operations are not synchronized; concurrent access may corrupt state.",
"**Integer overflow risk** -- TTL difference cast to `int` from `long` subtraction.",
"**Expiration scan is linear** -- scans entire table on every invocation.",
"**Expression must be deterministic** -- same logical transaction must produce same fingerprint.",
],
"recs": [
("Idempotency", "Use with message IDs or hash-based fingerprints for exactly-once processing"),
("High volume", "Monitor table size; long TTLs on high-volume routes consume memory"),
("Cluster", "In-memory table is JVM-local; use database-backed dedup for clustered deployments"),
],
},
{
"slug": "EBCDIC-Input",
"ui_type": "EBCDIC (Input)",
"class_name": "EbcdicInputProcessor",
"fqcn": "com.pilotfish.eip.modules.other.EbcdicInputProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "FORMAT_CONVERSION",
"glance": "This step **converts** the transaction data stream from **EBCDIC (CP500)** encoding to **ASCII**. Use it when receiving data from mainframe systems that use EBCDIC character encoding.",
"bullets": [
"**Converts** EBCDIC US (CP500) encoded bytes to ASCII.",
"**Uses** `EncodingUtil.convertEbcdic2Ascii()` utility.",
"**Clones** FileInputStream via inherited helper before conversion.",
"**No configuration options** beyond inherited ExecuteProcessor."
],
"conceptual": """\
EBCDIC (CP500) data stream
        |
        v
  EBCDIC (Input) Processor
        |
        +-- EncodingUtil.convertEbcdic2Ascii()
        |
        v
  ASCII data stream\
""",
"behavior": """\
1. Clone and close FileInputStream if applicable (inherited `cloneAndCloseFileInputStream`).
2. Pass stream to `EncodingUtil.convertEbcdic2Ascii()`.
3. `data.setDataStream(result)`.
4. Return `data`.\
""",
"options": [],
"attrs": "None written by this processor.",
"quirks": [
"**No encoding selection** -- hardcoded to CP500 -> ASCII conversion.",
"**IOException handling** -- wraps IOException in EIPException with message.",
"**FileInputStream special case** -- clones to cache first to avoid stream issues.",
],
"recs": [
("Mainframe integration", "Place early in route before any text-based processing"),
("Bidirectional", "Pair with EBCDIC (Output) for round-trip mainframe communication"),
],
},
{
"slug": "EBCDIC-Output",
"ui_type": "EBCDIC (Output)",
"class_name": "EbcdicOutputProcessor",
"fqcn": "com.pilotfish.eip.modules.other.EbcdicOutputProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "FORMAT_CONVERSION",
"glance": "This step **converts** the transaction data stream from **ASCII** to **EBCDIC US (CP500)** encoding. Use it when sending data to mainframe systems.",
"bullets": [
"**Converts** ASCII bytes to EBCDIC US (CP500) encoding.",
"**Uses** `EncodingUtil.convertAscii2Ebcdic()` utility.",
"**Clones** FileInputStream via inherited helper before conversion.",
"**No configuration options** beyond inherited ExecuteProcessor."
],
"conceptual": """\
ASCII data stream
        |
        v
  EBCDIC (Output) Processor
        |
        +-- EncodingUtil.convertAscii2Ebcdic()
        |
        v
  EBCDIC (CP500) data stream\
""",
"behavior": """\
1. Clone and close FileInputStream if applicable.
2. Pass stream to `EncodingUtil.convertAscii2Ebcdic()`.
3. `data.setDataStream(result)`.
4. Return `data`.\
""",
"options": [],
"attrs": "None written by this processor.",
"quirks": [
"**No encoding selection** -- hardcoded to ASCII -> CP500 conversion.",
"**Mirror of EBCDIC (Input)** -- same pattern, reverse direction.",
],
"recs": [
("Mainframe output", "Place late in route, just before transport to mainframe"),
("Bidirectional", "Pair with EBCDIC (Input) for round-trip mainframe communication"),
],
},
{
"slug": "EDI-999-Generation",
"ui_type": "EDI 999 Generation",
"class_name": "Edi999GenerationProcessor",
"fqcn": "com.pilotfish.eip.modules.transform.edi.Edi999GenerationProcessor",
"jar": "xcs-modules-transform-1.0.1.jar",
"categories": "EDI",
"glance": "This step **generates an EDI 999 acknowledgment** XML document from the current EDI XML transaction and SNIP validation results. Trading partner information can come from the inbound data or a database.",
"bullets": [
"**Transforms** EDI XML + SNIP results into a 999 acknowledgment via built-in XSLT.",
"**Trading partner** data sourced from inbound EDI or a JDBC database.",
"**Skip rules** -- optional XML file specifying SNIP rule IDs to ignore.",
"**Custom XSLT** option to override the built-in 999 transformation.",
"**Uses Saxon XSLT 3.1** engine for transformation."
],
"conceptual": """\
EDI XML + SNIP Validation Results
        |
        v
  EDI 999 Generation Processor
        |
        +-- built-in XSLT (with/without DB) or custom XSLT
        +-- Saxon 3.1 engine
        |
        v
  999 Acknowledgment XML -> setDataStream\
""",
"behavior": """\
1. Build XSLT parameters map: add skip-rule content if **Skip Rule ID File** is set.
2. If **Trading Partner From** = Database: add JDBC params (driver, URL, user, pass).
3. If **Use Custom XSLT** is true: load custom XSLT file, transform via `xsltTransform`.
4. Otherwise: load built-in XSLT (WithDB or WithoutDB variant); transform via `saxonXsltTransform`.
5. Reset the XSLT source stream for reuse.
6. `data.setDataStream(resultStream)`.
7. Return `data`.\
""",
"options": [
("Trading Partner From", "TP_FromDB", "Trigger", "Inbound EDI Data", "no", "Source of trading partner info: Database or Inbound EDI Data."),
("Skip Rule ID File", "SkipSnipRuleFile", "File", "empty", "no", "XML file listing SNIP rule IDs to ignore in 999 generation."),
("Use Custom XSLT", "UseCustomXSLT", "Boolean", "false", "no", "Override built-in 999 XSLT with a custom file."),
("Custom XSLT File", "CustomXSLTFile", "File", "empty", "yes", "Path to custom XSLT file. Visible when Use Custom XSLT is true."),
("User name", "UserName", "String", "empty", "yes", "DB username (Connection tab). Visible when TP from DB."),
("Password", "Password", "Password", "empty", "no", "DB password (Connection tab). Visible when TP from DB."),
("JDBC driver", "JdbcDriver", "JDBCDriver", "empty", "yes", "JDBC driver class (Connection tab). Visible when TP from DB."),
("JDBC URL", "JdbcURL", "String", "empty", "yes", "JDBC URL (Connection tab). Visible when TP from DB."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Static XSLT source** -- built-in XSLT loaded once and cached in static fields; stream reset after each use.",
"**Saxon 3.1 required** -- hardcoded to Saxon engine class.",
"**View buttons** -- UI provides buttons to view sample files, XSLT, and DB scripts (design-time only).",
"**DataSource option** -- supports JNDI DataSource as alternative to direct JDBC.",
],
"recs": [
("5010 workflows", "Standard 999 generation for X12 5010 acknowledgments"),
("Custom responses", "Use Custom XSLT when 999 format deviates from standard"),
("Database TP", "Requires trading partner DB tables; use View DB Script button for schema"),
],
},
{
"slug": "EDI-Validation",
"ui_type": "EDI Validation",
"class_name": "EdiValidationProcessor",
"fqcn": "com.pilotfish.eip.modules.transform.edi.EdiValidationProcessor",
"jar": "xcs-modules-transform-1.0.1.jar",
"categories": "EDI",
"glance": "This step **validates the ISA segment** of a raw EDI message, checking element lengths, delimiter correctness, and version-specific rules. It throws an exception listing all validation errors found.",
"bullets": [
"**Reads** the first 106 characters (ISA segment) of the raw EDI stream.",
"**Validates** all 16 ISA elements for correct length and format.",
"**Checks** version-specific rules for 4010 vs 5010 EDI.",
"**Throws** a consolidated exception if any validation errors are found.",
"**No configuration options** beyond inherited ExecuteProcessor."
],
"conceptual": """\
Raw EDI stream
        |
        v
  EDI Validation Processor
        |
        +-- read ISA (106 chars)
        +-- validate each ISA element
        |
        +-- errors found  -> throw EIPException with all errors
        +-- no errors     -> pass through unchanged
        |
        v
  Route continues (stream unchanged)\
""",
"behavior": """\
1. Copy data stream to EIP cache for preservation.
2. Read first 106 characters into buffer.
3. Validate ISA segment:
   - Must start with `ISA`.
   - Element delimiter (position 3) must not be alphanumeric.
   - Must have exactly 16 elements.
   - Each element checked for correct length (ISA01=2, ISA02=10, ..., ISA13=9, etc.).
   - ISA09/10 must be numeric (date/time).
   - ISA11: version-specific (repetition delimiter in 5010, `U` in 4010).
   - ISA14: must be `0` or `1`.
   - ISA15: must be `P` or `T`.
   - ISA16: subelement and segment delimiters must not be alphanumeric.
4. If errors found, throw `EIPException` with count and all messages.
5. Reset data stream from cache. Return `data`.\
""",
"options": [],
"attrs": "None written by this processor.",
"quirks": [
"**ISA-only validation** -- does not validate GS, ST, or transaction set content.",
"**Fixed 106-char read** -- assumes standard ISA length; non-standard EDI will fail.",
"**All errors collected** -- does not stop at first error; reports all violations.",
"**Version detection** -- reads ISA12 (version) to apply 4010 vs 5010 rules.",
],
"recs": [
("Intake validation", "Place early in EDI routes as a gateway check"),
("Full SNIP", "Pair with EDI SNIP Validation processor for comprehensive validation"),
("Error handling", "Route exception branch can log or generate 999 rejection"),
],
},
{
"slug": "EDI-to-Key-Values",
"ui_type": "EDI to Key Values",
"class_name": "EDIKeyValueProcessor",
"fqcn": "com.pilotfish.eip.modules.transform.edi.EDIKeyValueProcessor",
"jar": "xcs-modules-transform-1.0.1.jar",
"categories": "EDI",
"glance": "This step **converts raw EDI text** into key-value pairs, output as either plain text or structured XML. Each EDI segment element becomes a key (segment + element number) with its value.",
"bullets": [
"**Parses** raw EDI using delimiters extracted from the ISA segment.",
"**Outputs** plain text (key=value) or XML format.",
"**XML mode** uses Saxon push API with optional CDATA wrapping and UUID attributes.",
"**Detects** delimiters from ISA positions 3 (element) and 105 (segment)."
],
"conceptual": """\
Raw EDI text
        |
        v
  EDI to Key Values Processor
        |
        +-- parse segments and elements
        +-- plain text -> ISA_01=00\\nISA_02=...
        +-- XML        -> <XCSData><edi key="ISA_01">00</edi>...</XCSData>
        |
        v
  Key-value output -> setDataStream\
""",
"behavior": """\
1. Read entire EDI stream into byte array.
2. Extract element delimiter from byte[3], segment delimiter from byte[105].
3. Split EDI into segments by segment delimiter; split each segment by element delimiter.
4. Build list of `EDIKeyValue` objects (segment name, element value, segment number, element number).
5. If **Emit XML** is true: use Saxon push API to build XML with `<edi>` elements,
   optional CDATA wrapping, and optional UUID per element.
6. If **Emit XML** is false: write plain text with configurable separator.
7. Set result as transaction data stream.\
""",
"options": [
("Key-Value Separator", "plainTextSeparator", "String", "=", "no", "Separator between key and value in plain text mode."),
("Emit XML", "emitXML", "Boolean", "false", "no", "Output XML instead of plain text."),
("Wrap values in CDATA for XML", "cdataValues", "Boolean", "true", "no", "Wrap values in CDATA sections in XML mode."),
("Add UUID to XML", "includeUUID", "Boolean", "false", "no", "Add a unique UUID attribute to each XML element."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Hardcoded delimiter positions** -- element at byte 3, segment at byte 105 (standard ISA layout).",
"**Metacharacter escaping** -- segment/element delimiters are regex-escaped for splitting.",
"**CR/LF filtering** -- segments containing only CR or LF are skipped.",
"**Saxon push API** -- XML output uses `SaxonUtil.PROCESSOR` for streaming XML generation.",
],
"recs": [
("EDI analysis", "Use XML mode for downstream XSLT or XPath processing of EDI content"),
("Flat file output", "Plain text mode useful for simple EDI-to-CSV conversions"),
("Traceability", "Enable UUID for unique identification of each parsed element"),
],
},
{
"slug": "Email-Operation",
"ui_type": "Email Operation",
"class_name": "EmailOperationProcessor",
"fqcn": "com.pilotfish.eip.modules.email.EmailOperationProcessor",
"jar": "xcs-modules-email-1.0.1.jar",
"categories": "WEB, EMAIL",
"glance": "This step **performs post-processing operations** on an email message identified by its Message-ID. Operations include moving, deleting, or marking messages as read/unread in the source folder.",
"bullets": [
"**Connects** to an email server via IMAP/POP3 using configured credentials.",
"**Searches** the source folder for a message by Message-ID.",
"**Applies** post-processing operations (move, delete, mark read/unread).",
"**Uses** shared `EmailUtils` for connection and post-process logic."
],
"conceptual": """\
Message-ID + Source Folder
        |
        v
  Email Operation Processor
        |
        +-- connect to mail store
        +-- search source folder by Message-ID
        +-- apply post-process (move/delete/mark)
        |
        v
  Route continues (stream unchanged)\
""",
"behavior": """\
1. Read **Message ID** and **Source Folder** from configuration.
2. Generate email connection properties via `EmailUtils.generateEmailProperties()`.
3. Create `Session`, get `Store`, connect with username/password.
4. Open source folder in read-write mode (mode 2).
5. Search folder using `MessageIDTerm`.
6. Apply post-processes to found message via `EmailUtils.applyPostProcesses()`.
7. Return `data`.\
""",
"options": [
("Message ID", "MessageId", "String", "empty", "yes", "The Message-ID of the email to operate on."),
("Source Folder", "PollingEmailFolder", "String", "empty", "yes", "The source folder containing the message."),
],
"attrs": "None written by this processor. Connection options inherited from EmailUtils descriptors.",
"quirks": [
"**First match only** -- `messages[0]` used without checking if search returned results.",
"**Folder opened read-write** -- mode 2 required for move/delete operations.",
"**No connection close** -- store and folder not explicitly closed in finally block.",
"**Post-process options** -- actual operations configured via `EmailUtils.getPostprocessDescriptor()`.",
],
"recs": [
("Post-listener cleanup", "Use after Email POP3/IMAP Listener to move processed messages"),
("Error handling", "Wrap in try/catch to handle missing messages gracefully"),
("IMAP folders", "Ensure source folder name matches IMAP folder hierarchy exactly"),
],
},
{
"slug": "End-of-Line-Conversion",
"ui_type": "End of Line Conversion",
"class_name": "EOLProcessor",
"fqcn": "com.pilotfish.eip.modules.file.EOLProcessor",
"jar": "xcs-modules-file-1.0.1.jar",
"categories": "FORMAT_CONVERSION",
"glance": "This step **converts line endings** in the transaction data stream to a specified sequence (e.g., `\\r\\n` for Windows, `\\n` for Unix). Reads line-by-line and appends the configured end-of-line sequence.",
"bullets": [
"**Reads** the data stream line by line using `BufferedReader.readLine()`.",
"**Appends** the configured end-of-line sequence after each line.",
"**Supports** escape sequences: `\\\\r`, `\\\\n`, `\\\\t`.",
"**Replaces** the transaction stream with the re-formatted content."
],
"conceptual": """\
Data stream with mixed line endings
        |
        v
  End of Line Conversion Processor
        |
        +-- readLine() strips original EOL
        +-- append configured sequence
        |
        v
  Uniformly-terminated lines -> setDataStream\
""",
"behavior": """\
1. Read configured **Endline Sequence**; replace `\\\\r` -> `\\r`, `\\\\n` -> `\\n`, `\\\\t` -> `\\t`.
2. Create EIP cache and writer.
3. Read data stream line-by-line via `BufferedReader`.
4. Write each line + endline sequence to cache writer.
5. Close writer; set data stream to cache input stream.
6. Return `data`.\
""",
"options": [
("Endline Sequence", "EndlineSequence", "String", "\\\\r\\\\n", "yes", "The end-of-line sequence. Supports \\\\r \\\\n \\\\t escape codes."),
],
"attrs": "None written by this processor.",
"quirks": [
"**readLine() strips all EOL** -- `BufferedReader.readLine()` removes `\\r`, `\\n`, and `\\r\\n`.",
"**Trailing EOL** -- last line also gets the endline sequence appended (may add extra trailing newline).",
"**Custom replace method** -- uses iterative indexOf/substring replacement instead of String.replace.",
"**isConfigurationComplete** -- always returns true (no mandatory fields enforced).",
],
"recs": [
("Cross-platform", "Use `\\\\r\\\\n` for Windows, `\\\\n` for Unix/Linux targets"),
("Binary data", "Not suitable for binary streams; line-based reading corrupts binary content"),
("EDI", "Useful for normalizing EDI segment terminators"),
],
},
{
"slug": "Excel-Sheet-Converter",
"ui_type": "Excel Sheet Converter",
"class_name": "ExcelSheetProcessor",
"fqcn": "com.pilotfish.eip.modules.other.ExcelSheetProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "FORMAT_CONVERSION",
"glance": "This step **converts an Excel spreadsheet** (XLS or XLSX) into a delimited text file. Rows and columns are separated by configurable delimiters (default: tab and newline).",
"bullets": [
"**Reads** Excel files using Apache POI `WorkbookFactory` (XLS and XLSX).",
"**Converts** cells to text: numbers, dates (MM/dd/yyyy), strings, and blanks.",
"**Configurable** column and row delimiters (supports escape sequences).",
"**Supports** password-protected workbooks.",
"**Selects** a specific sheet by index."
],
"conceptual": """\
Excel file stream (XLS/XLSX)
        |
        v
  Excel Sheet Converter
        |
        +-- WorkbookFactory.create()
        +-- iterate rows and cells
        +-- format values + delimiters
        |
        v
  Delimited text -> setDataStream\
""",
"behavior": """\
1. Open workbook via `WorkbookFactory.create()` (with password if configured).
2. Get sheet at configured **Sheet Index**.
3. Iterate rows, then cells within each row:
   - **NUMERIC**: check if date-formatted -> `MM/dd/yyyy`; otherwise format as integer.
   - **STRING/BLANK**: output `getRichStringCellValue().getString()`.
   - **Other types**: throw `EIPException`.
4. Insert column delimiter between cells; handle gaps in cell indices.
5. Insert row delimiter between rows; append row delimiter after last row.
6. `data.setDataStream(new ByteArrayInputStream(output.getBytes()))`.
7. Close input stream quietly.\
""",
"options": [
("ColumnDelimiter", "ColDelimiterChar", "String", "\\\\t", "yes", "Column delimiter character(s). Supports escape sequences."),
("RowDelimiter", "RowDelimiterChar", "String", "\\\\n", "yes", "Row delimiter character(s). Supports escape sequences."),
("Sheet Index", "SheetIndex", "Integer", "0", "yes", "Zero-based index of the sheet to convert."),
("Password protected", "DocumentPassword", "Boolean", "false", "no", "Whether the workbook is password-protected."),
("Password", "Password", "Password", "empty", "no", "Workbook password. Visible when Password protected is true."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Numeric formatting** -- all numbers formatted as integers (0 decimal places) by default.",
"**Date detection** -- uses POI `DateUtil.isCellDateFormatted()`; custom date formats may not be detected.",
"**Unsupported cell types** -- FORMULA, BOOLEAN, ERROR cells throw EIPException.",
"**Gap handling** -- empty cells between populated cells emit extra column delimiters.",
"**Escape parsing** -- uses `JavaUtil.parseEscapes()` for delimiter strings.",
],
"recs": [
("CSV output", "Set column delimiter to `,` and row delimiter to `\\\\n`"),
("Multiple sheets", "Use one processor instance per sheet; chain for multi-sheet extraction"),
("Large files", "Monitor heap; entire workbook loaded into memory by POI"),
],
},
{
"slug": "Exception-Thrower",
"ui_type": "Exception Thrower",
"class_name": "ExceptionThrowerProcessor",
"fqcn": "com.pilotfish.eip.modules.other.ExceptionThrowerProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "PILOT_FISH",
"glance": "This step **unconditionally throws an exception** with a configured message. Use it to force error handling, test exception branches, or reject transactions that reach an invalid state.",
"bullets": [
"**Always throws** an `EIPException` with the configured message.",
"**Message supports** PilotFish expression resolution for dynamic content.",
"**Typically used** with conditional execution to throw only when conditions are met.",
"**Simplest** processor -- single option, single line of logic."
],
"conceptual": """\
Transaction arrives
        |
        v
  Exception Thrower Processor
        |
        +-- throw EIPException(message)
        |
        v
  Error branch / exception handler\
""",
"behavior": """\
1. Read configured **Message** (supports expression resolution).
2. `throw new EIPException(message)`.
3. (Method never returns.)\
""",
"options": [
("Message", "ExceptionMessage", "String", "empty", "yes", "The exception message text. Supports PilotFish expressions."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Always throws** -- `processData` never returns normally.",
"**Use conditional execution** -- pair with ExecuteProcessor expression to throw only when conditions are met.",
"**Expression support** -- message resolved via `getStringValue` which supports PilotFish expressions.",
],
"recs": [
("Testing", "Place on error branches to verify exception handling works correctly"),
("Validation", "Use conditional execution to reject invalid transactions"),
("Dynamic messages", "Include transaction attributes or OGNL expressions in the message"),
],
},
{
"slug": "Execute-Command-Line",
"ui_type": "Execute Command Line",
"class_name": "ExecuteCommandProcessor",
"fqcn": "com.pilotfish.eip.modules.other.ExecuteCommandProcessor",
"jar": "xcs-modules-other-1.0.1.jar",
"categories": "FILES",
"glance": "This step **executes an operating system command** and optionally replaces the transaction data stream with the command's output. When results-in-data is disabled, the command runs silently and the stream passes through unchanged.",
"bullets": [
"**Runs** a configured OS command via `CommandLineUtil.executeCommand()`.",
"**Results in Data** mode replaces the transaction stream with command output.",
"**Silent mode** preserves the original transaction data stream.",
"**Command configuration** delegated to shared `CommandLineUtil` descriptor."
],
"conceptual": """\
Transaction Data
        |
        v
  Execute Command Line Processor
        |
        +-- Results in Data = true  -> stream = command output
        +-- Results in Data = false -> stream unchanged, command runs silently
        |
        v
  Route continues\
""",
"behavior": """\
1. Check **Results in Data** flag.
2. If false: create backup of `data`, create new empty `TransactionData` with same attributes/IDs,
   execute command on empty data, copy attributes back to backup, return backup (original stream preserved).
3. If true: execute command on original `data`, return result (stream replaced with command output).
4. Command execution delegated to `CommandLineUtil.executeCommand(loader, manager, data)`.\
""",
"options": [
("Results in Data", "ResultsData", "Boolean", "true", "no", "When true, command output replaces the transaction stream. When false, command runs silently (Advanced tab)."),
],
"attrs": "Attributes may be set by `CommandLineUtil` during command execution. Command configuration options provided by `CommandLineUtil.getExecuteCommandLineConfigDescriptorWithData()`.",
"quirks": [
"**Silent mode creates new TransactionData** -- attributes are copied but some state may be lost.",
"**Command config delegated** -- actual command, working directory, etc. configured via CommandLineUtil descriptor.",
"**Platform-dependent** -- command syntax varies by OS.",
],
"recs": [
("External tools", "Use for calling system utilities like scripts, converters, or file operations"),
("Security", "Restrict command execution in production; validate inputs to prevent injection"),
("Timeout", "Configure via CommandLineUtil options to avoid hanging on long-running commands"),
],
},
{
"slug": "Execute-XQuery",
"ui_type": "Execute XQuery",
"class_name": "XQueryProcessor",
"fqcn": "com.pilotfish.eip.modules.xquery.XQueryProcessor",
"jar": "xcs-modules-xquery-1.0.1.jar",
"categories": "MISC",
"glance": "This step **executes an XQuery script** against the transaction XML data using the Saxon processor. The query result replaces the transaction stream, with configurable output serialization (XML, JSON, text, HTML, or adaptive).",
"bullets": [
"**Loads** an XQuery script from a configured file path.",
"**Executes** against the transaction data stream as the source document.",
"**Uses** Saxon `XQueryCompiler` and `XQueryEvaluator`.",
"**Supports** XML, JSON, text, HTML, and adaptive output methods."
],
"conceptual": """\
Transaction XML + XQuery script file
        |
        v
  Execute XQuery Processor
        |
        +-- compile XQuery
        +-- evaluate against XML source
        +-- serialize to configured output method
        |
        v
  Query result -> setDataStream\
""",
"behavior": """\
1. Read configured **XQuery output** method and **XQuery File** path.
2. Read script file content into string.
3. Compile XQuery via `SaxonUtil.PROCESSOR.newXQueryCompiler().compile()`.
4. Load evaluator, set transaction data stream as XML source.
5. Create `Serializer` with configured output method (xml/json/text/html/adaptive).
6. Run evaluator to serializer.
7. `data.setDataStream(new StringInputStream(output))`.
8. Return `data`.\
""",
"options": [
("XQuery output", "output", "Multiple choice", "xml", "no", "Output serialization method: xml, json, text, html, adaptive."),
("XQuery File", "XQueryFile", "File", "empty", "yes", "Path to the XQuery script file."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Saxon-dependent** -- uses `SaxonUtil.PROCESSOR`; Saxon must be on the classpath.",
"**File read each time** -- script file read on every invocation (not cached).",
"**Output method as QName** -- set via `new QName(\"method\")` on the serializer.",
"**Static OUTPUT_METHODS list** -- populated in static initializer block.",
],
"recs": [
("Complex queries", "Use XQuery 3.1 features for advanced XML transformations"),
("JSON output", "Select `json` output method for REST API response generation"),
("Performance", "Consider caching compiled XQuery for high-throughput routes"),
],
},
{
"slug": "FOP-Processor",
"ui_type": "FOP Processor",
"class_name": "XMLToPDFProcessor",
"fqcn": "com.pilotfish.eip.modules.imaging.XMLToPDFProcessor",
"jar": "xcs-modules-imaging-1.0.1.jar",
"categories": "FILES",
"glance": "This step **converts XSL-FO XML** into various output formats (PDF, RTF, PostScript, PNG, TIFF, PCL, or plain text) using Apache FOP. The formatted output replaces the transaction stream.",
"bullets": [
"**Processes** XSL-FO formatted XML via Apache FOP.",
"**Supports** PDF, RTF, TEXT, POSTSCRIPT, PNG, TIFF, and PCL output formats.",
"**Optional** custom FOP configuration file.",
"**Replaces** the transaction stream with the rendered output."
],
"conceptual": """\
XSL-FO XML stream
        |
        v
  FOP Processor
        |
        +-- FopFactory + MIME type
        +-- Transformer.transform() through FOP handler
        |
        v
  PDF / RTF / image bytes -> setDataStream\
""",
"behavior": """\
1. Load default `fop.xconf` from classpath; override with custom config file if specified.
2. Create `FopFactory` from config URI.
3. Create `FOUserAgent` and output buffer.
4. Create `Fop` instance with MIME type matching configured **Convert to** format.
5. Create identity `Transformer`; transform data stream through FOP's `SAXResult` handler.
6. `data.setDataStream(new ByteArrayInputStream(out.toByteArray()))`.
7. Close output stream. Return `data`.\
""",
"options": [
("Convert to", "pdftype", "Multiple choice", "PDF", "yes", "Output format: PDF, RTF, TEXT, POSTSCRIPT, PNG, TIFF, PCL."),
("FOP Config File", "FOP_CONFIG", "File", "empty", "no", "Path to custom FOP configuration file. Uses built-in fop.xconf if empty."),
],
"attrs": "None written by this processor.",
"quirks": [
"**XSL-FO required** -- input must be valid XSL-FO XML; raw XML or HTML will not render correctly.",
"**No ExecuteProcessor in own descriptor** -- creates fresh `ConfigurationDescriptor(true)` then adds parent's descriptor.",
"**Entire output buffered** -- `ByteArrayOutputStream` holds full rendered output in memory.",
"**Config file resolution** -- custom config resolved as File URI; relative paths relative to CWD.",
],
"recs": [
("PDF generation", "Pair with XSLT processor to transform XML to XSL-FO first"),
("Custom fonts", "Configure in custom `fop.xconf` file"),
("Large documents", "Monitor heap; FOP rendering can be memory-intensive"),
],
},
{
"slug": "File-Deletion",
"ui_type": "File Deletion",
"class_name": "FileDeletionProcessor",
"fqcn": "com.pilotfish.eip.modules.file.FileDeletionProcessor",
"jar": "xcs-modules-file-1.0.1.jar",
"categories": "FILES",
"glance": "This step **deletes a file or directory** (including all contents) from the file system. Optionally throws an exception if deletion fails.",
"bullets": [
"**Deletes** a file or recursively deletes a directory and its contents.",
"**Exception on Failure** controls whether deletion failures throw or are silent.",
"**Null path** -- if file cannot be resolved and exception mode is on, throws.",
"**Transaction stream** passes through unchanged."
],
"conceptual": """\
Configured file/directory path
        |
        v
  File Deletion Processor
        |
        +-- file exists  -> recursivelyDelete()
        +-- file null     -> throw or no-op based on setting
        |
        v
  Route continues (stream unchanged)\
""",
"behavior": """\
1. Read **Exception on Failure** flag.
2. Resolve **File Path** via `manager.getFile()`.
3. If file is not null: call `recursivelyDelete(file, fail)`.
   - If directory: list contents, recursively delete each child, then delete directory.
   - If file: delete directly.
   - On failure: throw `EIPException` if `fail` is true.
4. If file is null and `fail` is true: throw `EIPException`.
5. Return `data` (stream unchanged).\
""",
"options": [
("File Path", "FileName", "Path", "empty", "yes", "Path to the file or directory to delete."),
("Exception on Failure", "ExceptionOnFailure", "Boolean", "true", "no", "Throw an exception if deletion fails."),
],
"attrs": "None written by this processor.",
"quirks": [
"**Recursive deletion** -- directories deleted depth-first; fails if any child cannot be deleted.",
"**No atomic operation** -- partial deletion possible if a child file is locked.",
"**File.delete()** -- returns false on failure rather than throwing; behavior controlled by flag.",
],
"recs": [
("Cleanup", "Use after file-based processing to remove source files"),
("Safety", "Enable Exception on Failure in production to catch permission issues"),
("Symlinks", "Be cautious with symlinked directories; recursive delete follows links"),
],
},
{
"slug": "File-Initialization",
"ui_type": "File Initialization Processor",
"class_name": "FileAppendingInitializationProcessor",
"fqcn": "com.pilotfish.eip.modules.file.FileAppendingInitializationProcessor",
"jar": "xcs-modules-file-1.0.1.jar",
"categories": "FILES, ATTRIBUTES",
"glance": "This step **creates a file from the transaction data** if it does not already exist, then **replaces the transaction stream** with a specified transaction attribute value. Used to initialize output files for appending workflows.",
"bullets": [
"**Creates** target directory if it does not exist.",
"**Creates** the file and writes transaction data **only if the file does not exist**.",
"**Replaces** the transaction stream with a named transaction attribute value.",
"**Synchronized** -- thread-safe to prevent race conditions on file creation."
],
"conceptual": """\
Transaction Data + Attribute
        |
        v
  File Initialization Processor (synchronized)
        |
        +-- file missing -> create + write transaction data
        +-- file exists  -> skip creation
        |
        +-- stream = attribute value (InputStream/String/byte[])
        |
        v
  Route continues with attribute as stream\
""",
"behavior": """\
1. Acquire **synchronized lock** on this processor instance.
2. Resolve **Target Directory**; create with `mkdirs()` if absent.
3. Resolve **File Name**; create `File` in target directory.
4. If file does not exist: create it, copy transaction data stream to file via `FileOutputStream`.
5. Read **Attribute Name**; get attribute value from transaction.
6. Set data stream based on attribute type:
   - `InputStream` -> use directly
   - `String` -> wrap in `StringInputStream`
   - `byte[]` -> wrap in `ByteArrayInputStream`
   - Other -> convert via `toString()` and wrap
7. Return `data`.\
""",
"options": [
("Target Directory", "TargetDirectory", "Path", "empty", "no", "Directory for the output file. Created if absent."),
("File Name", "FileName", "String", "empty", "no", "Name of the file to create and initialize."),
("Attribute Name", "TransactionAttribute", "String", "empty", "no", "Transaction attribute whose value replaces the data stream."),
],
"attrs": "Reads the user-specified attribute; does not write any attributes.",
"quirks": [
"**Synchronized on instance** -- prevents concurrent file creation but serializes all transactions through this processor.",
"**Write-once semantics** -- file only written on first creation; subsequent calls skip the write.",
"**Attribute type handling** -- supports InputStream, String, byte[], and generic Object via toString().",
"**No append logic here** -- despite the class name, appending is handled elsewhere; this initializes.",
],
"recs": [
("Batch initialization", "Use to create header/template files before appending data rows"),
("Thread safety", "Synchronization ensures only one thread creates the initial file"),
("Attribute source", "Ensure the named attribute is populated before this processor runs"),
],
},
]


def write_md(proc):
    slug = proc["slug"]
    fname = f"PilotFish-{slug}-Reference-26R1.11.md"
    path = os.path.join(DOCS, fname)
    kebab = slug.lower()
    png_name = f"overview-{kebab}.png"
    make_png(kebab, proc["ui_type"])

    opt_rows = ""
    for o in proc["options"]:
        label, tag, typ, default, req, nuance = o
        opt_rows += f"\n## {label}\n\n"
        opt_rows += f"| Property | Value |\n|----------|-------|\n"
        opt_rows += f"| **UI label** | {label} |\n"
        opt_rows += f"| **Tag** | `{tag}` |\n"
        opt_rows += f"| **Type** | {typ} |\n"
        opt_rows += f"| **Default** | {default} |\n"
        opt_rows += f"| **Required** | {req} |\n\n"
        opt_rows += f"{nuance}\n"
    if not proc["options"]:
        opt_rows = "\nNo module-specific options. Only inherited AbstractProcessor options.\n"

    rec_table = ""
    for goal, guide in proc.get("recs", []):
        rec_table += f"| {goal} | {guide} |\n"

    quirk_list = ""
    for q in proc.get("quirks", []):
        quirk_list += f"{q}\n\n"

    md = f"""---
title: "PilotFish {proc['ui_type']} Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "{DATE}"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

{proc['glance']}

![At a glance (plain English)](../../_shared/overview-images/{png_name}){{ width=95% }}

"""
    for b in proc["bullets"]:
        md += f"- {b}\n"

    md += f"""
\\newpage

# Purpose

Deep dive into **{proc['ui_type']}** (`{proc['class_name']}`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `{proc['jar']}` |
| Implementation class | `{proc['fqcn']}` |
| Type string | `{proc['ui_type']}` |
| Categories | `{proc['categories']}` |

---

# 1. Conceptual model

```text
{proc['conceptual']}
```

---

# 2. High-level behavior (`processData`)

{proc['behavior']}

---

# 3. Configuration reference

{opt_rows}

## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

{proc['attrs']}

---

# 5. Known quirks and caveats

{quirk_list}

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
{rec_table}

---

# 7. Source index

| Topic | Path |
|-------|------|
| {proc['ui_type']} | `{proc['fqcn'].replace('.','/')}.java` |
| Module JAR | `{proc['jar']}` |

*Deep-dive -- {proc['ui_type']} Processor -- 26R1.11 -- August 2026.*
"""
    with open(path, "w") as f:
        f.write(md)
    return path


# Generate all
results = []
for p in PROCESSORS:
    md_path = write_md(p)
    results.append((p["slug"], md_path))

print(f"Generated {len(results)} MD files.")
for slug, path in results:
    print(f"  {slug}: {path}")
