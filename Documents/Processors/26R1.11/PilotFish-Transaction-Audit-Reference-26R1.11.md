---
title: "PilotFish Transaction Audit Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Persist the transaction data stream to the local file system.

![At a glance (plain English)](../../_shared/overview-images/overview-transaction-audit.png){ width=95% }

- **Read transaction stream into byte array.**
- **Parse bytes as XML document (namespace-aware per config).**
- **If Sub-Folder XPath is set: evaluate XPath on the document to get subfolder name**...
- **- Supports @{attributeName} for transaction attribute references.**

\newpage

# Purpose

Deep dive into **Transaction Audit** (`FileLoggingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.FileLoggingProcessor` |
| Type string | `Transaction Audit` |
| Categories | `FILES` |

---

# 1. High-level behavior (`processData`)

1. Read transaction stream into byte array.
2. Parse bytes as XML document (namespace-aware per config).
3. If Sub-Folder XPath is set: evaluate XPath on the document to get subfolder name.
   - Supports @{attributeName} for transaction attribute references.
   - Supports ${xpath} for XPath value extraction.
4. If Filename is set: prepend transactionID + '-' + evaluated filename.
5. Resolve Directory Root, append separator if missing.
6. Validate root exists and is a directory.
7. Create subfolder directories (mkdirs) if needed.
8. If no filename configured: use transactionID + '-' + currentTimeMillis.
9. Write byte array to resolved file path.
10. Reset transaction stream to ByteArrayInputStream of same bytes (pass-through).

---

# 2. Configuration reference

## 2.1 Directory Root

| Property | Value |
|----------|-------|
| **UI label** | Directory Root |
| **Tag** | `RootDirectoryPath` |
| **Type** | Path |
| **Default** | `empty` |
| **Nuance** | Root directory path for persisted files (required, must exist) |

## 2.2 Namespace Aware

| Property | Value |
|----------|-------|
| **UI label** | Namespace Aware |
| **Tag** | `NamespaceAware` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Enable namespace-aware XML parsing for XPath evaluation |

## 2.3 Sub-Folder XPath

| Property | Value |
|----------|-------|
| **UI label** | Sub-Folder XPath |
| **Tag** | `FolderXPath` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | XPath expression or @{attr}/${xpath} pattern for subfolder name |

## 2.4 Filename

| Property | Value |
|----------|-------|
| **UI label** | Filename |
| **Tag** | `FileName` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | Filename pattern (supports @{attr} and ${xpath} substitution) |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

None written. Reads transaction attributes via @{...} syntax.

---

# 4. Known quirks and caveats

1. Transaction data is parsed as XML even if only directory/filename uses XPath.
2. File is written with append=false (overwrites).
3. If XPath returns null the filename becomes 'null'.
4. Directory Root must pre-exist; processor will NOT create it (only subfolders).
5. Transaction stream is replaced with in-memory copy (not the original).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Auditing | Use for transaction audit trails with unique filenames |
| Disk space | Monitor target directory -- no automatic cleanup |
| Performance | Full stream read into memory; use judiciously with large payloads |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Transaction Audit processor | `com/pilotfish/eip/modules/file/FileLoggingProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Transaction Audit Processor -- 26R1.11 -- August 2026.*