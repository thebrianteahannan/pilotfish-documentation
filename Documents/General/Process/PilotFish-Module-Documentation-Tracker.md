---
title: "PilotFish Module Documentation Tracker"
author: "PilotFish Documentation Project"
date: "August 4, 2026"
geometry: "margin=0.45in,landscape"
fontsize: 8pt
header-includes:
- \setlength{\tabcolsep}{2.5pt}
- \renewcommand{\arraystretch}{1.15}
---

# PilotFish module documentation tracker

## Completion at a glance

| Metric | Value |
|--------|-------|
| **Overall catalog complete (26R1.11 UI types)** | **100.0%** (235 of 235) |
| **Listeners complete** | **100.0%** (51 of 51) |
| **Transports complete** | **100.0%** (40 of 40) |
| **Processors complete** | **100.0%** (144 of 144) |
| **Sandbox demo modules complete** | **100.0%** (27 of 27) |

Master list from **`eip.war.hs.26R1.11`**. Priority demos: `PilotFish Sandbox/Clients/Demos/`.

### How to read the matrix

| Symbol | Meaning |
|--------|---------|
| **Y** (version cols) | Deep-dive PDF exists for that **kind + version** |
| **Y** (D col) | Used in at least one Sandbox demo route |
| *(blank)* | Not generated yet |

- **XCS** -- Git/XCS · **22R1.211 ... 26R1.11** -- WAR · **Custom** -- Sandbox custom
- Class names soft-wrap at CamelCase boundaries so they do not overlap the **D** column.

**Inventory date:** August 4, 2026  
**Counts:** 51 listeners · 144 processors · 41 transports · 1 routing

### PDFs generated so far

| Module (UI type) | Kind | Versions | Sandbox demos |
|-----------------|------|----------|---------------|
| API XL | Listener | 26R1.11 | -- |
| AS2 | Listener | 26R1.11 | -- |
| AWS S3 | Listener | 26R1.11 | -- |
| AWS SQS | Listener | 26R1.11 | -- |
| Database Polling (SQL) | Listener | 26R1.11 | doc-healthcare-hl7-workflow, edi-837-snip-sqlserver, sqlserver-pilotfish-demo |
| Database Reporting | Listener | 26R1.11 | -- |
| Database Table (SQL) | Listener | 26R1.11 | -- |
| Database Table Insert Stage Listener | Listener | 26R1.11 | -- |
| Directory / File | Listener | 26R1.11, XCS | edi-835-oci-bucket, hl7-healthcare-automation |
| Directory ZIP | Listener | 26R1.11 | -- |
| Email (POP3/IMAP) | Listener | 26R1.11 | -- |
| Execute Command Line | Listener | 26R1.11 | -- |
| File Record Forking | Listener | 26R1.11 | -- |
| FTP / SFTP | Listener | 26R1.11 | edi-835-oci-bucket |
| Generic Socket | Listener | 26R1.11 | -- |
| Google Cloud Storage | Listener | 26R1.11 | -- |
| Hadoop HDFS | Listener | 26R1.11 | -- |
| HL7 LLP | Listener | 26R1.11 | medical-device-hl7-ehr, medical-lab-hl7-llp |
| HTTP Form File Post | Listener | 26R1.11 | -- |
| HTTP Form/POST | Listener | 26R1.11 | -- |
| HTTP Generic Post | Listener | 26R1.11 | -- |
| HTTP Get | Listener | 26R1.11 | -- |
| HTTP Post | Listener | 26R1.11 | -- |
| Kafka | Listener | 26R1.11 | -- |
| LDAP Search | Listener | 26R1.11 | -- |
| Legacy - JMS | Listener | 26R1.11 | -- |
| Legacy - WebSphere MQ Series Listener | Listener | 26R1.11 | -- |
| MongoDB | Listener | 26R1.11 | -- |
| MQTT | Listener | 26R1.11 | -- |
| MSMQ Listener | Listener | 26R1.11 | -- |
| Null (Empty/Trigger) | Listener | 26R1.11 | -- |
| Partial File Listener | Listener | 26R1.11 | -- |
| Process Orchestration | Listener | 26R1.11 | -- |
| Programmable (Trigger) | Listener | 26R1.11 | doc-healthcare-hl7-workflow, edi-837-snip-sqlserver |
| RabbitMQ | Listener | 26R1.11 | -- |
| Redis | Listener | 26R1.11 | -- |
| RESTful Web Service | Listener | 26R1.11 | fhir-patient-exchange |
| Saturation | Listener | 26R1.11 | -- |
| Serial | Listener | 26R1.11 | -- |
| SMTP Server | Listener | 26R1.11 | -- |
| SOAP Web Service | Listener | 26R1.11 | -- |
| Socrata Open Data | Listener | 26R1.11 | -- |
| Splunk Search | Listener | 26R1.11 | -- |
| Static Polling | Listener | 26R1.11 | -- |
| Statistical Collection | Listener | 26R1.11 | -- |
| Throttled CSV File | Listener | 26R1.11 | -- |
| Throttled EDI File | Listener | 26R1.11 | -- |
| Throttled File | Listener | 26R1.11 | -- |
| Transaction Event Listener | Listener | 26R1.11 | -- |
| UDP | Listener | 26R1.11 | -- |
| VistA RPC | Listener | 26R1.11 | -- |
| AL3 Compression | Processor | 26R1.11 | -- |
| AL3 Decompression | Processor | 26R1.11 | -- |
| AL3 Delimiting | Processor | 26R1.11 | -- |
| Ant Project Execution | Processor | 26R1.11 | -- |
| API XL | Processor | 26R1.11 | -- |
| Attribute Assertion | Processor | 26R1.11 | -- |
| Attribute Concatenation | Processor | 26R1.11 | -- |
| Attribute Population | Processor | 26R1.11 | doc-healthcare-hl7-workflow, edi-835-oci-bucket, fhir-patient-exchange |
| Attribute Removal | Processor | 26R1.11 | -- |
| Attributes to XML Content | Processor | 26R1.11 | -- |
| Authentication | Processor | 26R1.11 | -- |
| Automatic Character Encoding | Processor | 26R1.11 | -- |
| AWS Secret Retrieval | Processor | 26R1.11 | -- |
| AWS STS Role Token Retrieval | Processor | 26R1.11 | -- |
| AWS Textract | Processor | 26R1.11 | -- |
| AWS Transcribe | Processor | 26R1.11 | -- |
| Azure Blob Storage | Processor | 26R1.11 | -- |
| Azure File Storage | Processor | 26R1.11 | -- |
| Base64 (Input) | Processor | 26R1.11 | -- |
| Base64 (Output) | Processor | 26R1.11 | -- |
| Blank XML Into Data | Processor | 26R1.11 | -- |
| Byte Order Mark (BOM) Removal | Processor | 26R1.11 | -- |
| Call Route | Processor | 26R1.11 | -- |
| Character Encoding | Processor | 26R1.11 | -- |
| Command Line Data Escaping | Processor | 26R1.11 | -- |
| Command Line XML Generator | Processor | 26R1.11 | -- |
| Compare to Reference XML File | Processor | 26R1.11 | -- |
| Compression (ZIP) | Processor | 26R1.11 | -- |
| Content Wrapping | Processor | 26R1.11 | -- |
| Counter | Processor | 26R1.11 | -- |
| Data Attribute Swapper | Processor | 26R1.11 | edi-837-snip-sqlserver, fhir-patient-exchange |
| Database (SQL) | Processor | 26R1.11 | fhir-patient-exchange |
| Database Metadata Listing | Processor | 26R1.11 | -- |
| Database Query Processor | Processor | 26R1.11 | -- |
| Debug Processor | Processor | 26R1.11 | -- |
| Decompression (ZIP) | Processor | 26R1.11 | -- |
| DICOM Operation | Processor | 26R1.11 | -- |
| Directory Concatenation | Processor | 26R1.11 | -- |
| Directory Listing | Processor | 26R1.11 | -- |
| DOC Text Extractor | Processor | 26R1.11 | -- |
| Duplication Check | Processor | 26R1.11 | -- |
| EBCDIC (Input) | Processor | 26R1.11 | -- |
| EBCDIC (Output) | Processor | 26R1.11 | -- |
| EDI | Processor | 26R1.11 | edi-837-snip-sqlserver |
| EDI 999 Generation | Processor | 26R1.11 | -- |
| EDI Identification | Processor | 26R1.11 | -- |
| EDI SNIP Validation | Processor | 26R1.11 | edi-837-snip-sqlserver |
| EDI to Key Values | Processor | 26R1.11 | -- |
| EDI Validation | Processor | 26R1.11 | -- |
| eForms Filling Processor | Processor | 26R1.11 | -- |
| Email Operation | Processor | 26R1.11 | -- |
| End of Line Conversion | Processor | 26R1.11 | -- |
| Excel Sheet Converter | Processor | 26R1.11 | -- |
| Exception Thrower | Processor | 26R1.11 | -- |
| Execute Command Line | Processor | 26R1.11 | -- |
| Execute Script | Processor | 23R1.127, 26R1.11 | -- |
| Execute XQuery | Processor | 26R1.11 | -- |
| File Deletion | Processor | 26R1.11 | -- |
| File Initialization Processor | Processor | 26R1.11 | -- |
| File Operation | Processor | 26R1.11 | -- |
| File Time Setter | Processor | 26R1.11 | -- |
| File Writing | Processor | 26R1.11 | doc-healthcare-hl7-workflow, edi-835-oci-bucket, edi-837-snip-sqlserver, fhir-patient-exchange, hl7-healthcare-automation, medical-device-hl7-ehr, medical-lab-hl7-llp |
| FOP Processor | Processor | 26R1.11 | -- |
| GZIP Compression | Processor | 26R1.11 | -- |
| GZIP Decompression | Processor | 26R1.11 | -- |
| Hex (Output) | Processor | 26R1.11 | -- |
| HL7 Identification | Processor | 26R1.11 | -- |
| HL7 Validation | Processor | 26R1.11 | medical-device-hl7-ehr, medical-lab-hl7-llp |
| Http Response Headers | Processor | 26R1.11 | fhir-patient-exchange |
| Http Response Status Code | Processor | 26R1.11 | fhir-patient-exchange |
| HttpResponse to Stored Headers | Processor | 26R1.11 | -- |
| Jasper Reports | Processor | 26R1.11 | -- |
| Java Objects (Input) | Processor | 26R1.11 | -- |
| Java Objects (Output) | Processor | 26R1.11 | -- |
| JDBC Lookup Context Manager | Processor | 26R1.11 | -- |
| JSON Formatting | Processor | 26R1.11 | -- |
| JSON Web Token Generator | Processor | 26R1.11 | -- |
| JSON Web Token Validation | Processor | 26R1.11 | -- |
| Listener Trigger | Processor | 26R1.11 | -- |
| LLM XL | Processor | 26R1.11 | -- |
| Log Message | Processor | 26R1.11 | -- |
| MD5 Hashing | Processor | 26R1.11 | -- |
| MIME Attachments Input | Processor | 26R1.11 | -- |
| MIME Attachments Output | Processor | 26R1.11 | -- |
| MIME Configured Input | Processor | 26R1.11 | -- |
| MIME Configured Output | Processor | 26R1.11 | -- |
| MTOM Input | Processor | 26R1.11 | -- |
| MTOM Output | Processor | 26R1.11 | -- |
| Multipage TIFF to XML | Processor | 26R1.11 | -- |
| Namespace XML | Processor | 26R1.11 | -- |
| OGNL Joining Processor | Processor | 26R1.11 | -- |
| OpenAI | Processor | 26R1.11 | -- |
| Pause Transaction | Processor | 26R1.11 | -- |
| PDF Filling | Processor | 26R1.11 | -- |
| PDF Flatten Processor | Processor | 26R1.11 | -- |
| PDF Merge Processor | Processor | 26R1.11 | -- |
| PDF Text Extractor | Processor | 26R1.11 | -- |
| PDF To XML | Processor | 26R1.11 | -- |
| Peek | Processor | 26R1.11 | -- |
| PostgreSQL Copy | Processor | 26R1.11 | -- |
| Process Orchestration | Processor | 26R1.11 | -- |
| Properties to Attributes | Processor | 26R1.11 | -- |
| RabbitMQ Response | Processor | 26R1.11 | -- |
| Read/Write Attributes | Processor | 26R1.11 | -- |
| Record Extension | Processor | 26R1.11 | -- |
| RegEx Into Transaction Attribute | Processor | 26R1.11 | fhir-patient-exchange |
| Regular Expression (RegEx) | Processor | 26R1.11 | -- |
| RTF Text Extractor | Processor | 26R1.11 | -- |
| Schema Validation | Processor | 26R1.11 | -- |
| SHA1 Hashing | Processor | 26R1.11 | -- |
| Skip SNIP Validation Rules | Processor | 26R1.11 | -- |
| SOAP Attachment | Processor | 26R1.11 | -- |
| SOAP MTOM Unwrap Processor | Processor | 26R1.11 | -- |
| SOAP Unwrap | Processor | 26R1.11 | -- |
| SOAP Wrap | Processor | 26R1.11 | -- |
| Splunk Event Logging | Processor | 26R1.11 | -- |
| Static Attribute Map | Processor | 26R1.11 | -- |
| Static File | Processor | 26R1.11 | fhir-patient-exchange |
| Store Attribute | Processor | 26R1.11 | -- |
| Stream Normalizer | Processor | 26R1.11 | -- |
| Synchronous Response | Processor | 26R1.11 | -- |
| TAR Compression | Processor | 26R1.11 | -- |
| TAR Decompression | Processor | 26R1.11 | -- |
| Text RegEx Processor | Processor | 26R1.11 | -- |
| Throttling Response | Processor | 26R1.11 | -- |
| Token Introspection Validation | Processor | 26R1.11 | -- |
| Transaction Audit | Processor | 26R1.11 | -- |
| Transaction Data Population | Processor | 26R1.11 | -- |
| Transaction Database Insertion | Processor | 26R1.11 | -- |
| Transformation Service Processor | Processor | 26R1.11 | -- |
| URL Decoder | Processor | 26R1.11 | -- |
| UTF16 Decoding | Processor | 26R1.11 | -- |
| Validation | Processor | 26R1.11 | -- |
| VistA RPC Processor | Processor | 26R1.11 | -- |
| XML Formatting | Processor | 26R1.11 | -- |
| XML Normalization | Processor | 26R1.11 | -- |
| XML Wrap | Processor | 26R1.11 | -- |
| XPath | Processor | 26R1.11 | edi-835-oci-bucket, edi-837-snip-sqlserver |
| XPath (Un)Escaping | Processor | 26R1.11 | -- |
| XPath Encoding | Processor | 26R1.11 | -- |
| XPath Evaluation | Processor | 26R1.11 | doc-healthcare-hl7-workflow, edi-835-oci-bucket, edi-837-snip-sqlserver, fhir-patient-exchange |
| XPath Insertion | Processor | 26R1.11 | -- |
| XPath Value Retrieval | Processor | 26R1.11 | -- |
| XSLT Transformation | Processor | 26R1.11 | doc-healthcare-hl7-workflow, edi-835-oci-bucket, edi-837-snip-sqlserver, fhir-patient-exchange, hl7-healthcare-automation |
| ZIP Archive Compression | Processor | 26R1.11 | -- |
| ZIP Archive Decompression | Processor | 26R1.11 | -- |
| ZIP Decompress To Directory | Processor | 26R1.11 | -- |
| Conditional Node Router | Routing | 26R1.11 | edi-837-snip-sqlserver, fhir-patient-exchange, hl7-healthcare-automation |
| Ant | Transport | 26R1.11 | -- |
| API XL | Transport | 26R1.11 | -- |
| AS2 | Transport | 26R1.11 | -- |
| AWS S3 | Transport | 26R1.11 | -- |
| AWS SNS | Transport | 26R1.11 | -- |
| AWS SQS | Transport | 26R1.11 | -- |
| CLI Response | Transport | 26R1.11 | -- |
| Database (SQL) | Transport | 26R1.11 | hl7-healthcare-automation |
| Database Table (SQL) | Transport | 26R1.11 | -- |
| Directory / File | Transport | 26R1.11 | doc-healthcare-hl7-workflow, edi-835-oci-bucket, edi-837-snip-sqlserver, hl7-healthcare-automation, sqlserver-pilotfish-demo |
| Email (SMTP) | Transport | 26R1.11 | -- |
| Execute Command Line | Transport | 26R1.11 | -- |
| FTP / SFTP | Transport | 26R1.11 | -- |
| Generic Socket | Transport | 26R1.11 | -- |
| Google Cloud Storage | Transport | 26R1.11 | -- |
| Hadoop HDFS | Transport | 26R1.11 | -- |
| HL7 MLLP (Simple) | Transport | 26R1.11 | medical-device-hl7-ehr, medical-lab-hl7-llp |
| HTTP Form Post | Transport | 26R1.11 | -- |
| HTTP Post | Transport | 26R1.11 | -- |
| Kafka | Transport | 26R1.11 | -- |
| LDAP | Transport | 26R1.11 | -- |
| Legacy - JMS | Transport | 26R1.11 | -- |
| Legacy - WebSphere MQ Series Transport | Transport | 26R1.11 | -- |
| Listener Trigger | Transport | 26R1.11 | -- |
| MongoDB | Transport | 26R1.11 | -- |
| MQTT | Transport | 26R1.11 | -- |
| MSMQ Transport | Transport | 26R1.11 | -- |
| NULL Transport | Transport | 26R1.11 | -- |
| OciObjectStorageTransport | Transport | Custom | edi-835-oci-bucket |
| Ping / Fail | Transport | 26R1.11 | -- |
| Process Orchestration | Transport | 26R1.11 | -- |
| RabbitMQ | Transport | 26R1.11 | -- |
| Redis | Transport | 26R1.11 | -- |
| RESTful Web Service | Transport | 26R1.11 | -- |
| Route to Route | Transport | 26R1.11 | doc-healthcare-hl7-workflow, edi-837-snip-sqlserver |
| SOAP Web Service | Transport | 26R1.11 | -- |
| Socrata Open Data | Transport | 26R1.11 | -- |
| Splunk Event Logging | Transport | 26R1.11 | -- |
| Synchronous Response | Transport | 26R1.11 | fhir-patient-exchange |
| UDP | Transport | 26R1.11 | -- |
| VistA RPC | Transport | 26R1.11 | -- |

\newpage

# Listeners

**D** = Sandbox demo. **Y** in a version column = PDF present. Long class names are abbreviated with …

| UI type | Class | D | XCS | 22R1.211 | 23R1.127 | 24R1.132 | 25R1.43 | 26R1.11 | Custom |
|---|---|---|---|---|---|---|---|---|---|
| API XL | Http­Xml­Listener |  |  |  |  |  |  | Y |  |
| AS2 | As2­Listener |  |  |  |  |  |  | Y |  |
| AWS S3 | Aws­S3­Listener |  |  |  |  |  |  | Y |  |
| AWS SQS | Aws­SQSListener |  |  |  |  |  |  | Y |  |
| Database Polling (SQL) | Database­Sql­Listener | Y |  |  |  |  |  | Y |  |
| Database Reporting | Reporting­Stage… |  |  |  |  |  |  | Y |  |
| Database Table (SQL) | Database­Table… |  |  |  |  |  |  | Y |  |
| Database Table Insert Stage… | Database­Insert­Stage… |  |  |  |  |  |  | Y |  |
| Directory / File | Directory­Listener | Y | Y |  |  |  |  | Y |  |
| Directory ZIP | Directory­ZIPListener |  |  |  |  |  |  | Y |  |
| Email (POP3/IMAP) | Email­Listener |  |  |  |  |  |  | Y |  |
| Execute Command Line | Execute­Command­Line… |  |  |  |  |  |  | Y |  |
| File Record Forking | File­Record­Forking… |  |  |  |  |  |  | Y |  |
| FTP / SFTP | FTPListener | Y |  |  |  |  |  | Y |  |
| Generic Socket | Socket­Listener |  |  |  |  |  |  | Y |  |
| Google Cloud Storage | Google­Cloud­Storage… |  |  |  |  |  |  | Y |  |
| Hadoop HDFS | HDFSListener |  |  |  |  |  |  | Y |  |
| HL7 LLP | HL7­TCPListener | Y |  |  |  |  |  | Y |  |
| HTTP Form File Post | Http­Post­Attachment… |  |  |  |  |  |  | Y |  |
| HTTP Form/POST | Http­Form­Listener |  |  |  |  |  |  | Y |  |
| HTTP Generic Post | Http­Generic­Post… |  |  |  |  |  |  | Y |  |
| HTTP Get | Http­Get­Listener |  |  |  |  |  |  | Y |  |
| HTTP Post | Http­Post­Listener |  |  |  |  |  |  | Y |  |
| Kafka | Kafka­Listener |  |  |  |  |  |  | Y |  |
| LDAP Search | LDAPSearch­Listener |  |  |  |  |  |  | Y |  |
| Legacy - JMS | JMSListener |  |  |  |  |  |  | Y |  |
| Legacy - Web­Sphere MQ Serie… | MQListener |  |  |  |  |  |  | Y |  |
| Mongo­DB | Mongo­Db­Listener |  |  |  |  |  |  | Y |  |
| MQTT | MQTTListener |  |  |  |  |  |  | Y |  |
| MSMQ Listener | MSMQListener |  |  |  |  |  |  | Y |  |
| Null (Empty/Trigger) | Null­Listener |  |  |  |  |  |  | Y |  |
| Partial File Listener | Partial­File­Listener |  |  |  |  |  |  | Y |  |
| Process Orchestration | Orchestration… |  |  |  |  |  |  | Y |  |
| Programmable (Trigger) | Triggerable­Listener | Y |  |  |  |  |  | Y |  |
| Rabbit­MQ | Rabbit­MQListener |  |  |  |  |  |  | Y |  |
| Redis | Redis­Xml­Listener |  |  |  |  |  |  | Y |  |
| RESTful Web Service | RESTful­Web­Service… | Y |  |  |  |  |  | Y |  |
| Saturation | Low­Saturation… |  |  |  |  |  |  | Y |  |
| Serial | Serial­Port­Listener |  |  |  |  |  |  | Y |  |
| SMTP Server | Smtp­Listener |  |  |  |  |  |  | Y |  |
| SOAP Web Service | Soap­Http­Post­Listener |  |  |  |  |  |  | Y |  |
| Socrata Open Data | Soda­Listener |  |  |  |  |  |  | Y |  |
| Splunk Search | Splunk­Listener |  |  |  |  |  |  | Y |  |
| Static Polling | Static­Polling… |  |  |  |  |  |  | Y |  |
| Statistical Collection | Saturation­Listener |  |  |  |  |  |  | Y |  |
| Throttled CSV File | CSVThrottled­Directo… |  |  |  |  |  |  | Y |  |
| Throttled EDI File | EDIThrottled­Directo… |  |  |  |  |  |  | Y |  |
| Throttled File | Throttled­Directory… |  |  |  |  |  |  | Y |  |
| Transaction Event Listener | Transaction­Event… |  |  |  |  |  |  | Y |  |
| UDP | UDPListener |  |  |  |  |  |  | Y |  |
| Vist­A RPC | Vist­ARPCXml­Listener |  |  |  |  |  |  | Y |  |

\newpage

# Processors

**D** = Sandbox demo. **Y** in a version column = PDF present. Long class names are abbreviated with …

| UI type | Class | D | XCS | 22R1.211 | 23R1.127 | 24R1.132 | 25R1.43 | 26R1.11 | Custom |
|---|---|---|---|---|---|---|---|---|---|
| AL3 Compression | AL3­Compression… |  |  |  |  |  |  | Y |  |
| AL3 Decompression | AL3­Decompression… |  |  |  |  |  |  | Y |  |
| AL3 Delimiting | AL3­Delimiting… |  |  |  |  |  |  | Y |  |
| Ant Project Execution | Ant­Processor |  |  |  |  |  |  | Y |  |
| API XL | Http­Xml­Processor |  |  |  |  |  |  | Y |  |
| Attribute Assertion | Attribute­Assertion… |  |  |  |  |  |  | Y |  |
| Attribute Concatenation | Attribute­Concatenat… |  |  |  |  |  |  | Y |  |
| Attribute Removal | Attribute­Removal… |  |  |  |  |  |  | Y |  |
| Attributes to XML Content | Attributes­To­XML… |  |  |  |  |  |  | Y |  |
| Authentication | Authentication… |  |  |  |  |  |  | Y |  |
| Automatic Character Encoding | Automatic­Encoding… |  |  |  |  |  |  | Y |  |
| AWS Secret Retrieval | Aws­Secret­Retrieval… |  |  |  |  |  |  | Y |  |
| AWS STS Role Token Retrieval | Aws­STSToken­Retrieva… |  |  |  |  |  |  | Y |  |
| AWS Textract | Aws­Textract­Processor |  |  |  |  |  |  | Y |  |
| AWS Transcribe | Aws­Transcribe… |  |  |  |  |  |  | Y |  |
| Azure Blob Storage | Azure­Blob­Storage… |  |  |  |  |  |  | Y |  |
| Azure File Storage | Azure­File­Storage… |  |  |  |  |  |  | Y |  |
| Base64 (Input) | Base64­Input­Processor |  |  |  |  |  |  | Y |  |
| Base64 (Output) | Base64­Output… |  |  |  |  |  |  | Y |  |
| Blank XML Into Data | Blank­XMLInto­Data… |  |  |  |  |  |  | Y |  |
| Byte Order Mark (BOM) Remov… | BOMRemoval­Processor |  |  |  |  |  |  | Y |  |
| Call Route | Call­Route­Processor |  |  |  |  |  |  | Y |  |
| Character Encoding | Encoding­Conversion… |  |  |  |  |  |  | Y |  |
| Command Line Data Escaping | Command­Line­Escaping… |  |  |  |  |  |  | Y |  |
| Command Line XML Generator | Command­Line­Xml­Gener… |  |  |  |  |  |  | Y |  |
| Compare to Reference XML Fi… | XMLDifference… |  |  |  |  |  |  | Y |  |
| Compression (ZIP) | Zip­Processor |  |  |  |  |  |  | Y |  |
| Content Wrapping | Content­Wrapping… |  |  |  |  |  |  | Y |  |
| Counter | Counter­Processor |  |  |  |  |  |  | Y |  |
| Data Attribute Swapper | Save­Data­To­Attribute… | Y |  |  |  |  |  | Y |  |
| Database (SQL) | Database­Sql­Processor | Y |  |  |  |  |  | Y |  |
| Database Metadata Listing | Database­Metadata­Lis… |  |  |  |  |  |  | Y |  |
| Database Query Processor | Database­Query… |  |  |  |  |  |  | Y |  |
| Debug Processor | Debug­Processor |  |  |  |  |  |  | Y |  |
| Decompression (ZIP) | Unzip­Processor |  |  |  |  |  |  | Y |  |
| DICOM Operation | DICOMOperation… |  |  |  |  |  |  | Y |  |
| Directory Concatenation | Directory­Concatenat… |  |  |  |  |  |  | Y |  |
| Directory Listing | Directory­Listing… |  |  |  |  |  |  | Y |  |
| DOC Text Extractor | DOCTo­Text­Processor |  |  |  |  |  |  | Y |  |
| Duplication Check | Duplication­Check… |  |  |  |  |  |  | Y |  |
| EBCDIC (Input) | Ebcdic­Input­Processor |  |  |  |  |  |  | Y |  |
| EBCDIC (Output) | Ebcdic­Output… |  |  |  |  |  |  | Y |  |
| EDI 999 Generation | Edi999­Generation… |  |  |  |  |  |  | Y |  |
| EDI Identification | Edi­Identification… |  |  |  |  |  |  | Y |  |
| EDI SNIP Validation | Edi­SNIPValidation… | Y |  |  |  |  |  | Y |  |
| EDI to Key Values | EDIKey­Value­Processor |  |  |  |  |  |  | Y |  |
| EDI Validation | Edi­Validation… |  |  |  |  |  |  | Y |  |
| e­Forms Filling Processor | EForms­Filling… |  |  |  |  |  |  | Y |  |
| Email Operation | Email­Operation… |  |  |  |  |  |  | Y |  |
| End of Line Conversion | EOLProcessor |  |  |  |  |  |  | Y |  |
| Excel Sheet Converter | Excel­Sheet­Processor |  |  |  |  |  |  | Y |  |
| Exception Thrower | Exception­Thrower… |  |  |  |  |  |  | Y |  |
| Execute Command Line | Execute­Command… |  |  |  |  |  |  | Y |  |
| Execute Script | Execute­Script… |  |  |  | Y |  |  | Y |  |
| Execute XQuery | XQuery­Processor |  |  |  |  |  |  | Y |  |
| File Deletion | File­Deletion… |  |  |  |  |  |  | Y |  |
| File Initialization … | File­Appending­Initia… |  |  |  |  |  |  | Y |  |
| File Operation | File­Operation… |  |  |  |  |  |  | Y |  |
| File Time Setter | File­Time­Setter… |  |  |  |  |  |  | Y |  |
| File Writing | File­Write­Processor | Y |  |  |  |  |  | Y |  |
| FOP Processor | XMLTo­PDFProcessor |  |  |  |  |  |  | Y |  |
| GZIP Compression | GZIPCompression… |  |  |  |  |  |  | Y |  |
| GZIP Decompression | GZIPDecompression… |  |  |  |  |  |  | Y |  |
| Hex (Output) | Hexadecimal­Output… |  |  |  |  |  |  | Y |  |
| HL7 Identification | HL7­Identification… |  |  |  |  |  |  | Y |  |
| HL7 Validation | HL7­Validation… | Y |  |  |  |  |  | Y |  |
| Http Response Headers | Add­Http­Response­Head… | Y |  |  |  |  |  | Y |  |
| Http Response Status Code | Http­Response­Code… | Y |  |  |  |  |  | Y |  |
| Http­Response to Stored Head… | Http­Response­To­Store… |  |  |  |  |  |  | Y |  |
| Jasper Reports | Jasper­Reports… |  |  |  |  |  |  | Y |  |
| Java Objects (Input) | Java­Object­Input… |  |  |  |  |  |  | Y |  |
| Java Objects (Output) | Java­Object­Output… |  |  |  |  |  |  | Y |  |
| JDBC Lookup Context Manager | JDBCLookup­Context… |  |  |  |  |  |  | Y |  |
| JSON Formatting | JSONFormatting… |  |  |  |  |  |  | Y |  |
| JSON Web Token Generator | JWTGenerator… |  |  |  |  |  |  | Y |  |
| JSON Web Token Validation | OAuth2­JWTValidation… |  |  |  |  |  |  | Y |  |
| Listener Trigger | Listener­Triggering… |  |  |  |  |  |  | Y |  |
| LLM XL | LLMXLProcessor |  |  |  |  |  |  | Y |  |
| Log Message | Log­Message­Processor |  |  |  |  |  |  | Y |  |
| MD5 Hashing | MD5­Hashing­Processor |  |  |  |  |  |  | Y |  |
| MIME Attachments Input | Attachment­Input… |  |  |  |  |  |  | Y |  |
| MIME Attachments Output | Attachment­Output… |  |  |  |  |  |  | Y |  |
| MIME Configured Input | Mime­Input­Processor |  |  |  |  |  |  | Y |  |
| MIME Configured Output | Mime­Output­Processor |  |  |  |  |  |  | Y |  |
| MTOM Input | MTOMInput­Processor |  |  |  |  |  |  | Y |  |
| MTOM Output | MTOMOutput­Processor |  |  |  |  |  |  | Y |  |
| Multipage TIFF to XML | Multipage­TIFF… |  |  |  |  |  |  | Y |  |
| Namespace XML | Namespace­Output… |  |  |  |  |  |  | Y |  |
| OGNL Joining Processor | OGNLJoining­Processor |  |  |  |  |  |  | Y |  |
| Open­AI | Open­AIProcessor |  |  |  |  |  |  | Y |  |
| Pause Transaction | Pause­Processor |  |  |  |  |  |  | Y |  |
| PDF Filling | Fill­PDFProcessor |  |  |  |  |  |  | Y |  |
| PDF Flatten Processor | PDFFlatten­Processor |  |  |  |  |  |  | Y |  |
| PDF Merge Processor | PDFMerge­Processor |  |  |  |  |  |  | Y |  |
| PDF Text Extractor | PDFTo­Text­Processor |  |  |  |  |  |  | Y |  |
| PDF To XML | PDFTo­XMLProcessor |  |  |  |  |  |  | Y |  |
| Peek | Peek­Processor |  |  |  |  |  |  | Y |  |
| Postgre­SQL Copy | Postgres­Copy… |  |  |  |  |  |  | Y |  |
| Process Orchestration | Orchestration… |  |  |  |  |  |  | Y |  |
| Properties to Attributes | Properties­To­Attribu… |  |  |  |  |  |  | Y |  |
| Rabbit­MQ Response | Rabbit­MQResponse­Cod… |  |  |  |  |  |  | Y |  |
| Read/Write Attributes | Read­Write­Attribute… |  |  |  |  |  |  | Y |  |
| Record Extension | Record­Extender… |  |  |  |  |  |  | Y |  |
| Reg­Ex Into Transaction Attr… | Reg­Ex­Into­Transactio… | Y |  |  |  |  |  | Y |  |
| Regular Expression (Reg­Ex) | Reg­Ex­Processor |  |  |  |  |  |  | Y |  |
| RTF Text Extractor | RTFTo­Text­Processor |  |  |  |  |  |  | Y |  |
| Schema Validation | Schema­Validation… |  |  |  |  |  |  | Y |  |
| SHA1 Hashing | SHA1­Hashing­Processor |  |  |  |  |  |  | Y |  |
| Skip SNIP Validation Rules | Skip­SNIPValidation­R… |  |  |  |  |  |  | Y |  |
| SOAP Attachment | SOAPAttachment… |  |  |  |  |  |  | Y |  |
| SOAP MTOM Unwrap Processor | Soap­MTOMUnwrap… |  |  |  |  |  |  | Y |  |
| SOAP Unwrap | SOAPUnwrap­Processor |  |  |  |  |  |  | Y |  |
| SOAP Wrap | SOAPWrap­Processor |  |  |  |  |  |  | Y |  |
| Splunk Event Logging | Splunk­Log­Event… |  |  |  |  |  |  | Y |  |
| Static Attribute Map | Static­Attribute­Map… |  |  |  |  |  |  | Y |  |
| Static File | Static­File­Processor | Y |  |  |  |  |  | Y |  |
| Store Attribute | Store­Attribute… |  |  |  |  |  |  | Y |  |
| Stream Normalizer | Stream­Normalizer… |  |  |  |  |  |  | Y |  |
| Synchronous Response | Synchronous­Response… |  |  |  |  |  |  | Y |  |
| TAR Compression | TARCompression… |  |  |  |  |  |  | Y |  |
| TAR Decompression | TARDecompression… |  |  |  |  |  |  | Y |  |
| Text Reg­Ex Processor | Text­Reg­Ex­Processor |  |  |  |  |  |  | Y |  |
| Throttling Response | Throttling­Response… |  |  |  |  |  |  | Y |  |
| Token Introspection Validat… | OAuth2­Token­Introspe… |  |  |  |  |  |  | Y |  |
| Transaction Audit | File­Logging­Processor |  |  |  |  |  |  | Y |  |
| Transaction Data Population | Transaction­Data­Popu… |  |  |  |  |  |  | Y |  |
| Transaction Database Insert… | Database­Insertion… |  |  |  |  |  |  | Y |  |
| Transformation Service … | Transformation­Servi… |  |  |  |  |  |  | Y |  |
| URL Decoder | URLDecoder­Processor |  |  |  |  |  |  | Y |  |
| UTF16 Decoding | UTF16­Decoding… |  |  |  |  |  |  | Y |  |
| Validation | Validation­Processor |  |  |  |  |  |  | Y |  |
| Vist­A RPC Processor | Vista­Rpc­Processor |  |  |  |  |  |  | Y |  |
| XML Formatting | XMLFormatting… |  |  |  |  |  |  | Y |  |
| XML Normalization | XMLNormalization… |  |  |  |  |  |  | Y |  |
| XML Wrap | XMLWrap­Processor |  |  |  |  |  |  | Y |  |
| XPath (Un)Escaping | XPath­Escaping… |  |  |  |  |  |  | Y |  |
| XPath Encoding | XPath­Encoding… |  |  |  |  |  |  | Y |  |
| XPath Evaluation | XPath­Evaluator… | Y |  |  |  |  |  | Y |  |
| XPath Insertion | XPath­Insertion… |  |  |  |  |  |  | Y |  |
| XPath Value Retrieval | XPath­Value­Processor |  |  |  |  |  |  | Y |  |
| XSLT Transformation | XSLTProcessor | Y |  |  |  |  |  | Y |  |
| ZIP Archive Compression | ZIPArchive­Compressi… |  |  |  |  |  |  | Y |  |
| ZIP Archive Decompression | ZIPArchive­Decompres… |  |  |  |  |  |  | Y |  |
| ZIP Decompress To Directory | ZIPArchive­Decompres… |  |  |  |  |  |  | Y |  |

\newpage

# Transports

**D** = Sandbox demo. **Y** in a version column = PDF present. Long class names are abbreviated with …

| UI type | Class | D | XCS | 22R1.211 | 23R1.127 | 24R1.132 | 25R1.43 | 26R1.11 | Custom |
|---|---|---|---|---|---|---|---|---|---|
| Ant | Ant­Transport |  |  |  |  |  |  | Y |  |
| API XL | Http­Xml­Transport |  |  |  |  |  |  | Y |  |
| AS2 | As2­Transport |  |  |  |  |  |  | Y |  |
| AWS S3 | Aws­S3­Transport |  |  |  |  |  |  | Y |  |
| AWS SNS | Aws­Sns­Transport |  |  |  |  |  |  | Y |  |
| AWS SQS | Aws­SQSTransport |  |  |  |  |  |  | Y |  |
| CLI Response | CLIResponse­Transport |  |  |  |  |  |  | Y |  |
| Database (SQL) | Database­Sql­Transport | Y |  |  |  |  |  | Y |  |
| Database Table (SQL) | Database­Table… |  |  |  |  |  |  | Y |  |
| Directory / File | Directory­Transport | Y |  |  |  |  |  | Y |  |
| Email (SMTP) | Email­Transport |  |  |  |  |  |  | Y |  |
| Execute Command Line | Execute­Command­Line… |  |  |  |  |  |  | Y |  |
| FTP / SFTP | FTPTransport |  |  |  |  |  |  | Y |  |
| Generic Socket | Socket­Transport |  |  |  |  |  |  | Y |  |
| Google Cloud Storage | Google­Cloud­Storage… |  |  |  |  |  |  | Y |  |
| Hadoop HDFS | HDFSTransport |  |  |  |  |  |  | Y |  |
| HL7 MLLP (Simple) | HL7­Simple­Transport | Y |  |  |  |  |  | Y |  |
| HTTP Form Post | Http­Form­Post… |  |  |  |  |  |  | Y |  |
| HTTP Post | Http­Post­Transport |  |  |  |  |  |  | Y |  |
| Kafka | Kafka­Transport |  |  |  |  |  |  | Y |  |
| LDAP | Ldap­Transport |  |  |  |  |  |  | Y |  |
| Legacy - JMS | JMSTransport |  |  |  |  |  |  | Y |  |
| Legacy - Web­Sphere MQ Serie… | MQTransport |  |  |  |  |  |  | Y |  |
| Listener Trigger | Listener­Triggering… |  |  |  |  |  |  | Y |  |
| Mongo­DB | Mongo­Db­Transport |  |  |  |  |  |  | Y |  |
| MQTT | MQTTTransport |  |  |  |  |  |  | Y |  |
| MSMQ Transport | MSMQTransport |  |  |  |  |  |  | Y |  |
| NULL Transport | Null­Transport |  |  |  |  |  |  | Y |  |
| Oci­Object­Storage­Transport | Oci­Object­Storage… | Y |  |  |  |  |  |  | Y |
| Ping / Fail | Ping­Transport |  |  |  |  |  |  | Y |  |
| Process Orchestration | Orchestration… |  |  |  |  |  |  | Y |  |
| Rabbit­MQ | Rabbit­MQTransport |  |  |  |  |  |  | Y |  |
| Redis | Redis­Xml­Transport |  |  |  |  |  |  | Y |  |
| RESTful Web Service | RESTful­Web­Service… |  |  |  |  |  |  | Y |  |
| Route to Route | EIPTransport | Y |  |  |  |  |  | Y |  |
| SOAP Web Service | Soap­Http­Post… |  |  |  |  |  |  | Y |  |
| Socrata Open Data | Soda­Transport |  |  |  |  |  |  | Y |  |
| Splunk Event Logging | Splunk­Transport |  |  |  |  |  |  | Y |  |
| Synchronous Response | Synchronous­Response… | Y |  |  |  |  |  | Y |  |
| UDP | UDPTransport |  |  |  |  |  |  | Y |  |
| Vist­A RPC | Vist­ARPCXml­Transport |  |  |  |  |  |  | Y |  |

\newpage

# Routings

**D** = Sandbox demo. **Y** in a version column = PDF present. Long class names are abbreviated with …

| UI type | Class | D | XCS | 22R1.211 | 23R1.127 | 24R1.132 | 25R1.43 | 26R1.11 | Custom |
|---|---|---|---|---|---|---|---|---|---|
| Conditional Node Router | Conditional­Node­Rout… | Y |  |  |  |  |  | Y |  |

\newpage

# Notes

1. Family completion (Listeners / Transports / Processors) is tracked separately on page 1.
2. Dialect guides (SQL / CSV / API XL / EDI / HL7 XML) are not module rows; in docs-search they appear under **Transformations**.
3. Conditional Node Router is under `Documents/Routing/`. OCI transport is Custom.
4. Artifacts: `module-inventory-26R1.11.json`, `tracker-progress.json`.

*Updated August 4, 2026.*
