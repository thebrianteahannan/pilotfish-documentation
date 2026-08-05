---
title: "PilotFish Directory Concatenation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **merges an XML file from disk** with the current transaction XML into a single combined XML document. Both the transaction body and the file must be valid XML.

![At a glance (plain English)](../../_shared/overview-images/overview-directory-concatenation.png){ width=95% }

- **Reads** a specified file from a directory path.
- **Combines** the file's XML with the transaction's XML using `CombinedDocumentBuilder`.
- **Requires** both inputs to be valid XML documents.
- **Replaces** the transaction stream with the merged XML.

\newpage

# Purpose

Deep dive into **Directory Concatenation** (`DirectoryConcatenationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.DirectoryConcatenationProcessor` |
| Type string | `Directory Concatenation` |
| Categories | `FILES` |

---

# 1. Conceptual model

```text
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
  Merged XML document -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Resolve **Directory Path** (parsed for expressions); ensure trailing slash.
2. Resolve **File name** (parsed for expressions).
3. Validate file exists, is readable, and is writable (writable check is legacy).
4. Create `CombinedDocumentBuilder`; add transaction stream, then file stream.
5. Get combined `Document`; serialize via `Transformer` to `StringWriter`.
6. `data.setDataStream(new ByteArrayInputStream(writer.toString().getBytes()))`.
7. Return `data`.

---

# 3. Configuration reference


## Directory Path

| Property | Value |
|----------|-------|
| **UI label** | Directory Path |
| **Tag** | `DCPPath` |
| **Type** | String |
| **Default** | C:/ |
| **Required** | yes |

Directory containing the file to concatenate.

## File name

| Property | Value |
|----------|-------|
| **UI label** | File name |
| **Tag** | `DCPFileName` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Name of the XML file to merge with the transaction.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Both must be XML** -- non-XML inputs cause parse exceptions.

**Writable check** -- file is checked for write permission even though it is only read (legacy).

**Expression parsing** -- directory and filename support PilotFish expression resolution.

**Full DOM in memory** -- both documents loaded into DOM for combination.

**Static utility methods** -- `deleteFile` and `moveFile` are public static but unused by processData.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| XML merging | Ensure both documents have compatible schemas for downstream processing |
| Dynamic paths | Use PilotFish expressions in Directory Path and File name for runtime resolution |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Directory Concatenation | `com/pilotfish/eip/modules/file/DirectoryConcatenationProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |

*Deep-dive -- Directory Concatenation Processor -- 26R1.11 -- August 2026.*
