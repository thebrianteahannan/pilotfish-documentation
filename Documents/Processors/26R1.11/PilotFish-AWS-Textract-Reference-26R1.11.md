---
title: "PilotFish AWS Textract Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **sends an image** (from the transaction body) to AWS Textract for OCR text detection and replaces the transaction data with an XML representation of the detected text blocks.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-textract.png){ width=95% }

- **Uploads** the transaction data stream as a document image to Textract.
- **Calls** DetectDocumentText for OCR analysis.
- **Builds** XML output with block type, confidence, page, and text.
- **Replaces** transaction data with the `<TextResponse>` XML.

\newpage

# Purpose

Deep dive into **AWS Textract** (`AwsTextractProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.aws.textract.AwsTextractProcessor` |
| Processor type string | `AWS Textract` |
| Categories | `AWS, CLOUD` |

---

# 1. High-level behavior (`processData`)

1. Build TextractClient using AWS credentials and region.
2. Read transaction data stream into SdkBytes.
3. Build Document object from bytes.
4. Call `client.detectDocumentText(request)`.
5. Iterate response blocks; for each block append:
   `<Block type="..." confidence="..." page="...">escaped_text</Block>`
6. Wrap all blocks in `<TextResponse>...</TextResponse>`.
7. Set transaction data stream to the XML string.
8. On TextractException -> wrap and throw EIPException.

---

# 2. Configuration reference

## 3.1 AWS Credentials (shared)

Provided by `AwsCredentialsHelper.getCredentialDescriptor()`.

## 3.2 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

No additional processor-specific options.

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Synchronous API** -- uses DetectDocumentText (not async StartDocumentTextDetection).
2. **Size limit** -- AWS Textract limits inline documents to 10 MB.
3. **XML escaping** -- uses `StringEscapeUtils.escapeXml()` for text content.
4. **Image formats** -- supports PNG, JPEG, TIFF, PDF (single page).
5. **Confidence float** -- raw float value from AWS (0-100 scale).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Large documents | Consider S3-based async Textract for >10 MB |
| Structured forms | Use AnalyzeDocument API (not exposed here) for tables/forms |
| Post-processing | Apply XSLT after this processor to extract specific fields |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| AWS Textract | `com/pilotfish/eip/modules/aws/textract/AwsTextractProcessor.java` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |

---

*Deep-dive documentation -- AWS Textract Processor -- 26R1.11 -- August 2026.*
