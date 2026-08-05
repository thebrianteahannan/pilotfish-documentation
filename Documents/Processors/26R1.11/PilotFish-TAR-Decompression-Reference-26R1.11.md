---
title: "PilotFish TAR Decompression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Decompresses data in a TAR file.

![At a glance (plain English)](../../_shared/overview-images/overview-tar-decompression.png){ width=95% }

- **Create file-backed cache and open PrintWriter.**
- **Open TarInputStream over transaction data stream.**
- **Write <XCSData> root open tag.**
- **For each TarEntry:**

\newpage

# Purpose

Deep dive into **TAR Decompression** (`TARDecompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.archive.TARDecompressionProcessor` |
| Type string | `TAR Decompression` |
| Categories | `COMPRESSION` |

---

# 1. High-level behavior (`processData`)

1. Create file-backed cache and open PrintWriter.
2. Open TarInputStream over transaction data stream.
3. Write <XCSData> root open tag.
4. For each TarEntry:
   a. If directory: update path tracker.
   b. If file: determine MIME type, decide encoding (text vs base64).
   c. Write <File path=... name=... encoding=...> element.
   d. If ForceBase64 or binary MIME: base64-encode entry bytes.
   e. If XML text: copy raw to output.
   f. Else: wrap in CDATA.
5. Write </XCSData>, close streams.
6. Set transaction data to cache stream.
7. Set attribute com.pilotfish.eip.achiveFileCount to file count.

---

# 2. Configuration reference

## 2.1 Force Base64 Encoding

| Property | Value |
|----------|-------|
| **UI label** | Force Base64 Encoding |
| **Tag** | `ForceBase64Encoding` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Force all archive entries to be Base64-encoded regardless of MIME type |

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

Sets: com.pilotfish.eip.achiveFileCount (Integer -- number of files extracted)

---

# 4. Known quirks and caveats

1. Output XML uses 'achiveFileCount' (typo in attribute name -- historical).
2. Text detection based on MimetypesFileTypeMap -- may misclassify unknown extensions.
3. Directory entries update a path variable but path only appends (no pop on exit).
4. No configurable output encoding -- output is platform default.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Pipeline design | Follow with XPath or RegEx processor to extract individual file content |
| Binary data | Enable Force Base64 for consistent downstream handling |
| Chaining | Pairs with TAR Compression for round-trip archive workflows |

---

# 6. Source index

| Topic | Path |
|-------|------|
| TAR Decompression processor | `com/pilotfish/eip/modules/archive/TARDecompressionProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- TAR Decompression Processor -- 26R1.11 -- August 2026.*