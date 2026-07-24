---
title: "PilotFish Module Documentation Tracker"
author: "PilotFish Documentation Project"
date: "July 24, 2026"
geometry: "margin=0.5in,landscape"
fontsize: 8pt
---

# PilotFish module documentation tracker

Master list of **Listeners**, **Processors**, and **Transports** from **`eip.war.hs.26R1.11`**, with a matrix of which source versions already have a deep-dive PDF in this project.

## How to read the matrix

| Symbol | Meaning |
|--------|---------|
| **Yes** | Deep-dive PDF exists under `Documents/` for that **kind + version** |
| *(blank)* | Not generated yet |

- **XCS** — documented from the Git/XCS source tree
- **22R1.211 … 26R1.11** — documented from that WAR

**Inventory date:** July 24, 2026 · **Modules:** 51 listeners, 144 processors, 41 transports

## Documentation progress summary

- **Listeners:** 1 of 51 UI types documented in at least one version
- **Processors:** 4 of 144 UI types documented in at least one version
- **Transports:** 0 of 40 UI types documented in at least one version

### PDFs generated so far

| Module (UI type) | Kind | Versions documented | PDF path(s) |
|-----------------|------|---------------------|-------------|
| Directory / File | Listener | 26R1.11, XCS | `Listeners/26R1.11/PilotFish-Directory-Listener-Reference-26R1.11.pdf`; `Listeners/XCS/PilotFish-Directory-Listener-Reference.pdf` |
| Data Attribute Swapper | Processor | 26R1.11 | `Processors/26R1.11/PilotFish-Data-Attribute-Swapper-Reference-26R1.11.pdf` |
| Execute Script | Processor | 23R1.127, 26R1.11 | `Processors/23R1.127/PilotFish-Execute-Script-Reference-23R1.127.pdf`; `Processors/26R1.11/PilotFish-Execute-Script-Reference-26R1.11.pdf` |
| Process Orchestration | Processor | 26R1.11 | `Processors/26R1.11/PilotFish-Orchestration-Processor-Reference-26R1.11.pdf` |
| EDI Identification | Processor | 26R1.11 | `Processors/26R1.11/PilotFish-EDI-Identification-Reference-26R1.11.pdf` |

\newpage

# Listeners

UI types from 26R1.11 classes in the `AbstractListener` hierarchy that implement `getType()`.

| UI type (eiConsole) | Class | XCS | 22R1.211 | 23R1.127 | 24R1.132 | 25R1.43 | 26R1.11 |
|---|---|---|---|---|---|---|---|
| API XL | `HttpXmlListener` |  |  |  |  |  |  |
| AS2 | `As2Listener` |  |  |  |  |  |  |
| AWS S3 | `AwsS3Listener` |  |  |  |  |  |  |
| AWS SQS | `AwsSQSListener` |  |  |  |  |  |  |
| Database Polling (SQL) | `DatabaseSqlListener` |  |  |  |  |  |  |
| Database Reporting | `ReportingStageListener` |  |  |  |  |  |  |
| Database Table (SQL) | `DatabaseTableListener` |  |  |  |  |  |  |
| Database Table Insert Stage Listener | `DatabaseInsertStageListener` |  |  |  |  |  |  |
| Directory / File | `DirectoryListener` | **Yes** |  |  |  |  | **Yes** |
| Directory ZIP | `DirectoryZIPListener` |  |  |  |  |  |  |
| Email (POP3/IMAP) | `EmailListener` |  |  |  |  |  |  |
| Execute Command Line | `ExecuteCommandLineListener` |  |  |  |  |  |  |
| File Record Forking | `FileRecordForkingListener` |  |  |  |  |  |  |
| FTP / SFTP | `FTPListener` |  |  |  |  |  |  |
| Generic Socket | `SocketListener` |  |  |  |  |  |  |
| Google Cloud Storage | `GoogleCloudStorageListener` |  |  |  |  |  |  |
| Hadoop HDFS | `HDFSListener` |  |  |  |  |  |  |
| HL7 LLP | `HL7TCPListener` |  |  |  |  |  |  |
| HTTP Form File Post | `HttpPostAttachmentListener` |  |  |  |  |  |  |
| HTTP Form/POST | `HttpFormListener` |  |  |  |  |  |  |
| HTTP Generic Post | `HttpGenericPostListener` |  |  |  |  |  |  |
| HTTP Get | `HttpGetListener` |  |  |  |  |  |  |
| HTTP Post | `HttpPostListener` |  |  |  |  |  |  |
| Kafka | `KafkaListener` |  |  |  |  |  |  |
| LDAP Search | `LDAPSearchListener` |  |  |  |  |  |  |
| Legacy - JMS | `JMSListener` |  |  |  |  |  |  |
| Legacy - WebSphere MQ Series Listener | `MQListener` |  |  |  |  |  |  |
| MongoDB | `MongoDbListener` |  |  |  |  |  |  |
| MQTT | `MQTTListener` |  |  |  |  |  |  |
| MSMQ Listener | `MSMQListener` |  |  |  |  |  |  |
| Null (Empty/Trigger) | `NullListener` |  |  |  |  |  |  |
| Partial File Listener | `PartialFileListener` |  |  |  |  |  |  |
| Process Orchestration | `OrchestrationListener` |  |  |  |  |  |  |
| Programmable (Trigger) | `TriggerableListener` |  |  |  |  |  |  |
| RabbitMQ | `RabbitMQListener` |  |  |  |  |  |  |
| Redis | `RedisXmlListener` |  |  |  |  |  |  |
| RESTful Web Service | `RESTfulWebServiceListener` |  |  |  |  |  |  |
| Saturation | `LowSaturationListener` |  |  |  |  |  |  |
| Serial | `SerialPortListener` |  |  |  |  |  |  |
| SMTP Server | `SmtpListener` |  |  |  |  |  |  |
| SOAP Web Service | `SoapHttpPostListener` |  |  |  |  |  |  |
| Socrata Open Data | `SodaListener` |  |  |  |  |  |  |
| Splunk Search | `SplunkListener` |  |  |  |  |  |  |
| Static Polling | `StaticPollingListener` |  |  |  |  |  |  |
| Statistical Collection | `SaturationListener` |  |  |  |  |  |  |
| Throttled CSV File | `CSVThrottledDirectoryListener` |  |  |  |  |  |  |
| Throttled EDI File | `EDIThrottledDirectoryListener` |  |  |  |  |  |  |
| Throttled File | `ThrottledDirectoryListener` |  |  |  |  |  |  |
| Transaction Event Listener | `TransactionEventListener` |  |  |  |  |  |  |
| UDP | `UDPListener` |  |  |  |  |  |  |
| VistA RPC | `VistARPCXmlListener` |  |  |  |  |  |  |

\newpage

# Processors

UI types from 26R1.11 classes in the `AbstractProcessor` hierarchy that implement `getType()`.

| UI type (eiConsole) | Class | XCS | 22R1.211 | 23R1.127 | 24R1.132 | 25R1.43 | 26R1.11 |
|---|---|---|---|---|---|---|---|
| AL3 Compression | `AL3CompressionProcessor` |  |  |  |  |  |  |
| AL3 Decompression | `AL3DecompressionProcessor` |  |  |  |  |  |  |
| AL3 Delimiting | `AL3DelimitingProcessor` |  |  |  |  |  |  |
| Ant Project Execution | `AntProcessor` |  |  |  |  |  |  |
| API XL | `HttpXmlProcessor` |  |  |  |  |  |  |
| Attribute Assertion | `AttributeAssertionProcessor` |  |  |  |  |  |  |
| Attribute Concatenation | `AttributeConcatenationProcessor` |  |  |  |  |  |  |
| Attribute Removal | `AttributeRemovalProcessor` |  |  |  |  |  |  |
| Attributes to XML Content | `AttributesToXMLProcessor` |  |  |  |  |  |  |
| Authentication | `AuthenticationProcessor` |  |  |  |  |  |  |
| Automatic Character Encoding | `AutomaticEncodingProcessor` |  |  |  |  |  |  |
| AWS Secret Retrieval | `AwsSecretRetrievalProcessor` |  |  |  |  |  |  |
| AWS STS Role Token Retrieval | `AwsSTSTokenRetrievalProcessor` |  |  |  |  |  |  |
| AWS Textract | `AwsTextractProcessor` |  |  |  |  |  |  |
| AWS Transcribe | `AwsTranscribeProcessor` |  |  |  |  |  |  |
| Azure Blob Storage | `AzureBlobStorageProcessor` |  |  |  |  |  |  |
| Azure File Storage | `AzureFileStorageProcessor` |  |  |  |  |  |  |
| Base64 (Input) | `Base64InputProcessor` |  |  |  |  |  |  |
| Base64 (Output) | `Base64OutputProcessor` |  |  |  |  |  |  |
| Blank XML Into Data | `BlankXMLIntoDataProcessor` |  |  |  |  |  |  |
| Byte Order Mark (BOM) Removal | `BOMRemovalProcessor` |  |  |  |  |  |  |
| Call Route | `CallRouteProcessor` |  |  |  |  |  |  |
| Character Encoding | `EncodingConversionProcessor` |  |  |  |  |  |  |
| Command Line Data Escaping | `CommandLineEscapingProcessor` |  |  |  |  |  |  |
| Command Line XML Generator | `CommandLineXmlGeneratorProcessor` |  |  |  |  |  |  |
| Compare to Reference XML File | `XMLDifferenceProcessor` |  |  |  |  |  |  |
| Compression (ZIP) | `ZipProcessor` |  |  |  |  |  |  |
| Content Wrapping | `ContentWrappingProcessor` |  |  |  |  |  |  |
| Counter | `CounterProcessor` |  |  |  |  |  |  |
| Data Attribute Swapper | `SaveDataToAttributeProcessor` |  |  |  |  |  | **Yes** |
| Database (SQL) | `DatabaseSqlProcessor` |  |  |  |  |  |  |
| Database Metadata Listing | `DatabaseMetadataListingProcessor` |  |  |  |  |  |  |
| Database Query Processor | `DatabaseQueryProcessor` |  |  |  |  |  |  |
| Debug Processor | `DebugProcessor` |  |  |  |  |  |  |
| Decompression (ZIP) | `UnzipProcessor` |  |  |  |  |  |  |
| DICOM Operation | `DICOMOperationProcessor` |  |  |  |  |  |  |
| Directory Concatenation | `DirectoryConcatenationProcessor` |  |  |  |  |  |  |
| Directory Listing | `DirectoryListingProcessor` |  |  |  |  |  |  |
| DOC Text Extractor | `DOCToTextProcessor` |  |  |  |  |  |  |
| Duplication Check | `DuplicationCheckProcessor` |  |  |  |  |  |  |
| EBCDIC (Input) | `EbcdicInputProcessor` |  |  |  |  |  |  |
| EBCDIC (Output) | `EbcdicOutputProcessor` |  |  |  |  |  |  |
| EDI 999 Generation | `Edi999GenerationProcessor` |  |  |  |  |  |  |
| EDI Identification | `EdiIdentificationProcessor` |  |  |  |  |  | Yes |
| EDI SNIP Validation | `EdiSNIPValidationProcessor` |  |  |  |  |  |  |
| EDI to Key Values | `EDIKeyValueProcessor` |  |  |  |  |  |  |
| EDI Validation | `EdiValidationProcessor` |  |  |  |  |  |  |
| eForms Filling Processor | `EFormsFillingProcessor` |  |  |  |  |  |  |
| Email Operation | `EmailOperationProcessor` |  |  |  |  |  |  |
| End of Line Conversion | `EOLProcessor` |  |  |  |  |  |  |
| Excel Sheet Converter | `ExcelSheetProcessor` |  |  |  |  |  |  |
| Exception Thrower | `ExceptionThrowerProcessor` |  |  |  |  |  |  |
| Execute Command Line | `ExecuteCommandProcessor` |  |  |  |  |  |  |
| Execute Script | `ExecuteScriptProcessor` |  |  | **Yes** |  |  | **Yes** |
| Execute XQuery | `XQueryProcessor` |  |  |  |  |  |  |
| File Deletion | `FileDeletionProcessor` |  |  |  |  |  |  |
| File Initialization Processor | `FileAppendingInitializationProcessor` |  |  |  |  |  |  |
| File Operation | `FileOperationProcessor` |  |  |  |  |  |  |
| File Time Setter | `FileTimeSetterProcessor` |  |  |  |  |  |  |
| File Writing | `FileWriteProcessor` |  |  |  |  |  |  |
| FOP Processor | `XMLToPDFProcessor` |  |  |  |  |  |  |
| GZIP Compression | `GZIPCompressionProcessor` |  |  |  |  |  |  |
| GZIP Decompression | `GZIPDecompressionProcessor` |  |  |  |  |  |  |
| Hex (Output) | `HexadecimalOutputProcessor` |  |  |  |  |  |  |
| HL7 Identification | `HL7IdentificationProcessor` |  |  |  |  |  |  |
| HL7 Validation | `HL7ValidationProcessor` |  |  |  |  |  |  |
| Http Response Headers | `AddHttpResponseHeadersProcessor` |  |  |  |  |  |  |
| Http Response Status Code | `HttpResponseCodeProcessor` |  |  |  |  |  |  |
| HttpResponse to Stored Headers | `HttpResponseToStoredHeadersProcessor` |  |  |  |  |  |  |
| Jasper Reports | `JasperReportsProcessor` |  |  |  |  |  |  |
| Java Objects (Input) | `JavaObjectInputProcessor` |  |  |  |  |  |  |
| Java Objects (Output) | `JavaObjectOutputProcessor` |  |  |  |  |  |  |
| JDBC Lookup Context Manager | `JDBCLookupContextProcessor` |  |  |  |  |  |  |
| JSON Formatting | `JSONFormattingProcessor` |  |  |  |  |  |  |
| JSON Web Token Generator | `JWTGeneratorProcessor` |  |  |  |  |  |  |
| JSON Web Token Validation | `OAuth2JWTValidationProcessor` |  |  |  |  |  |  |
| Listener Trigger | `ListenerTriggeringProcessor` |  |  |  |  |  |  |
| LLM XL | `LLMXLProcessor` |  |  |  |  |  |  |
| Log Message | `LogMessageProcessor` |  |  |  |  |  |  |
| MD5 Hashing | `MD5HashingProcessor` |  |  |  |  |  |  |
| MIME Attachments Input | `AttachmentInputProcessor` |  |  |  |  |  |  |
| MIME Attachments Output | `AttachmentOutputProcessor` |  |  |  |  |  |  |
| MIME Configured Input | `MimeInputProcessor` |  |  |  |  |  |  |
| MIME Configured Output | `MimeOutputProcessor` |  |  |  |  |  |  |
| MTOM Input | `MTOMInputProcessor` |  |  |  |  |  |  |
| MTOM Output | `MTOMOutputProcessor` |  |  |  |  |  |  |
| Multipage TIFF to XML | `MultipageTIFFProcessor` |  |  |  |  |  |  |
| Namespace XML | `NamespaceOutputProcessor` |  |  |  |  |  |  |
| OGNL Joining Processor | `OGNLJoiningProcessor` |  |  |  |  |  |  |
| OpenAI | `OpenAIProcessor` |  |  |  |  |  |  |
| Pause Transaction | `PauseProcessor` |  |  |  |  |  |  |
| PDF Filling | `FillPDFProcessor` |  |  |  |  |  |  |
| PDF Flatten Processor | `PDFFlattenProcessor` |  |  |  |  |  |  |
| PDF Merge Processor | `PDFMergeProcessor` |  |  |  |  |  |  |
| PDF Text Extractor | `PDFToTextProcessor` |  |  |  |  |  |  |
| PDF To XML | `PDFToXMLProcessor` |  |  |  |  |  |  |
| Peek | `PeekProcessor` |  |  |  |  |  |  |
| PostgreSQL Copy | `PostgresCopyProcessor` |  |  |  |  |  |  |
| Process Orchestration | `OrchestrationProcessor` |  |  |  |  |  | **Yes** |
| Properties to Attributes | `PropertiesToAttributesProcessor` |  |  |  |  |  |  |
| RabbitMQ Response | `RabbitMQResponseCodeProcessor` |  |  |  |  |  |  |
| Read/Write Attributes | `ReadWriteAttributeProcessor` |  |  |  |  |  |  |
| Record Extension | `RecordExtenderProcessor` |  |  |  |  |  |  |
| RegEx Into Transaction Attribute | `RegExIntoTransactionAttributeProcessor` |  |  |  |  |  |  |
| Regular Expression (RegEx) | `RegExProcessor` |  |  |  |  |  |  |
| RTF Text Extractor | `RTFToTextProcessor` |  |  |  |  |  |  |
| Schema Validation | `SchemaValidationProcessor` |  |  |  |  |  |  |
| SHA1 Hashing | `SHA1HashingProcessor` |  |  |  |  |  |  |
| Skip SNIP Validation Rules | `SkipSNIPValidationResultProcessor` |  |  |  |  |  |  |
| SOAP Attachment | `SOAPAttachmentProcessor` |  |  |  |  |  |  |
| SOAP MTOM Unwrap Processor | `SoapMTOMUnwrapProcessor` |  |  |  |  |  |  |
| SOAP Unwrap | `SOAPUnwrapProcessor` |  |  |  |  |  |  |
| SOAP Wrap | `SOAPWrapProcessor` |  |  |  |  |  |  |
| Splunk Event Logging | `SplunkLogEventProcessor` |  |  |  |  |  |  |
| Static Attribute Map | `StaticAttributeMapProcessor` |  |  |  |  |  |  |
| Static File | `StaticFileProcessor` |  |  |  |  |  |  |
| Store Attribute | `StoreAttributeProcessor` |  |  |  |  |  |  |
| Stream Normalizer | `StreamNormalizerProcessor` |  |  |  |  |  |  |
| Synchronous Response | `SynchronousResponseProcessor` |  |  |  |  |  |  |
| TAR Compression | `TARCompressionProcessor` |  |  |  |  |  |  |
| TAR Decompression | `TARDecompressionProcessor` |  |  |  |  |  |  |
| Text RegEx Processor | `TextRegExProcessor` |  |  |  |  |  |  |
| Throttling Response | `ThrottlingResponseProcessor` |  |  |  |  |  |  |
| Token Introspection Validation | `OAuth2TokenIntrospectionProcessor` |  |  |  |  |  |  |
| Transaction Audit | `FileLoggingProcessor` |  |  |  |  |  |  |
| Transaction Data Population | `TransactionDataPopulationProcessor` |  |  |  |  |  |  |
| Transaction Database Insertion | `DatabaseInsertionProcessor` |  |  |  |  |  |  |
| Transformation Service Processor | `TransformationServiceProcessor` |  |  |  |  |  |  |
| URL Decoder | `URLDecoderProcessor` |  |  |  |  |  |  |
| UTF16 Decoding | `UTF16DecodingProcessor` |  |  |  |  |  |  |
| Validation | `ValidationProcessor` |  |  |  |  |  |  |
| VistA RPC Processor | `VistaRpcProcessor` |  |  |  |  |  |  |
| XML Formatting | `XMLFormattingProcessor` |  |  |  |  |  |  |
| XML Normalization | `XMLNormalizationProcessor` |  |  |  |  |  |  |
| XML Wrap | `XMLWrapProcessor` |  |  |  |  |  |  |
| XPath (Un)Escaping | `XPathEscapingProcessor` |  |  |  |  |  |  |
| XPath Encoding | `XPathEncodingProcessor` |  |  |  |  |  |  |
| XPath Evaluation | `XPathEvaluatorProcessor` |  |  |  |  |  |  |
| XPath Insertion | `XPathInsertionProcessor` |  |  |  |  |  |  |
| XPath Value Retrieval | `XPathValueProcessor` |  |  |  |  |  |  |
| XSLT Transformation | `XSLTProcessor` |  |  |  |  |  |  |
| ZIP Archive Compression | `ZIPArchiveCompressionProcessor` |  |  |  |  |  |  |
| ZIP Archive Decompression | `ZIPArchiveDecompressionProcessor` |  |  |  |  |  |  |
| ZIP Decompress To Directory | `ZIPArchiveDecompressToDirProcessor` |  |  |  |  |  |  |

\newpage

# Transports

UI types from 26R1.11 classes in the `AbstractTransport` hierarchy that implement `getType()`.

| UI type (eiConsole) | Class | XCS | 22R1.211 | 23R1.127 | 24R1.132 | 25R1.43 | 26R1.11 |
|---|---|---|---|---|---|---|---|
| Ant | `AntTransport` |  |  |  |  |  |  |
| API XL | `HttpXmlTransport` |  |  |  |  |  |  |
| AS2 | `As2Transport` |  |  |  |  |  |  |
| AWS S3 | `AwsS3Transport` |  |  |  |  |  |  |
| AWS SNS | `AwsSnsTransport` |  |  |  |  |  |  |
| AWS SQS | `AwsSQSTransport` |  |  |  |  |  |  |
| CLI Response | `CLIResponseTransport` |  |  |  |  |  |  |
| Database (SQL) | `DatabaseSqlTransport` |  |  |  |  |  |  |
| Database Table (SQL) | `DatabaseTableTransport` |  |  |  |  |  |  |
| Directory / File | `DirectoryTransport` |  |  |  |  |  |  |
| Email (SMTP) | `EmailTransport` |  |  |  |  |  |  |
| Execute Command Line | `ExecuteCommandLineTransport` |  |  |  |  |  |  |
| FTP / SFTP | `FTPTransport` |  |  |  |  |  |  |
| Generic Socket | `SocketTransport` |  |  |  |  |  |  |
| Google Cloud Storage | `GoogleCloudStorageTransport` |  |  |  |  |  |  |
| Hadoop HDFS | `HDFSTransport` |  |  |  |  |  |  |
| HL7 MLLP (Simple) | `HL7SimpleTransport` |  |  |  |  |  |  |
| HTTP Form Post | `HttpFormPostTransport` |  |  |  |  |  |  |
| HTTP Post | `HttpPostTransport` |  |  |  |  |  |  |
| Kafka | `KafkaTransport` |  |  |  |  |  |  |
| LDAP | `LdapTransport` |  |  |  |  |  |  |
| Legacy - JMS | `JMSTransport` |  |  |  |  |  |  |
| Legacy - WebSphere MQ Series Transport | `MQTransport` |  |  |  |  |  |  |
| Listener Trigger | `ListenerTriggeringTransport` |  |  |  |  |  |  |
| MongoDB | `MongoDbTransport` |  |  |  |  |  |  |
| MQTT | `MQTTTransport` |  |  |  |  |  |  |
| MSMQ Transport | `MSMQTransport` |  |  |  |  |  |  |
| NULL Transport | `NullTransport` |  |  |  |  |  |  |
| Ping / Fail | `PingTransport` |  |  |  |  |  |  |
| Process Orchestration | `OrchestrationTransport` |  |  |  |  |  |  |
| RabbitMQ | `RabbitMQTransport` |  |  |  |  |  |  |
| Redis | `RedisXmlTransport` |  |  |  |  |  |  |
| RESTful Web Service | `RESTfulWebServiceTransport` |  |  |  |  |  |  |
| Route to Route | `EIPTransport` |  |  |  |  |  |  |
| SOAP Web Service | `SoapHttpPostTransport` |  |  |  |  |  |  |
| Socrata Open Data | `SodaTransport` |  |  |  |  |  |  |
| Splunk Event Logging | `SplunkTransport` |  |  |  |  |  |  |
| Synchronous Response | `SynchronousResponseTransport` |  |  |  |  |  |  |
| UDP | `UDPTransport` |  |  |  |  |  |  |
| VistA RPC | `VistARPCXmlTransport` |  |  |  |  |  |  |

\newpage

# Notes

1. Master list is from **26R1.11**. Older WARs may differ — regenerate when documenting another version.
2. Shared UI names across kinds (e.g. **Process Orchestration**) are tracked per kind. A Processor PDF does not mark Listener/Transport done.
3. Update this tracker when adding PDFs under `Documents/{Listeners|Processors|Transports}/<version>/`.
4. JSON inventory: `Documents/General/Process/module-inventory-26R1.11.json`.

*Generated July 2026.*
