---
title: "PilotFish Directory Listing Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **lists the files** in a directory and outputs the listing as formatted XML. Optionally recurses into subdirectories.

![At a glance (plain English)](../../_shared/overview-images/overview-directory-listing.png){ width=95% }

- **Scans** a configured directory for files.
- **Optionally recurses** into subdirectories when enabled.
- **Serializes** the listing to XML via JAXB (`DirectoryListing` model).
- **Replaces** the transaction stream with the directory listing XML.

\newpage

# Purpose

Deep dive into **Directory Listing** (`DirectoryListingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.DirectoryListingProcessor` |
| Type string | `Directory Listing` |
| Categories | `FILES` |

---

# 1. Conceptual model

```text
Configured directory path
        |
        v
  Directory Listing Processor
        |
        +-- new DirectoryListing(dir, recursive)
        +-- JAXB marshal -> XML
        |
        v
  File listing XML -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Resolve **Directory** path via `manager.getFile()`.
2. Read **Recursive** boolean flag.
3. Create `DirectoryListing` model object with directory and recursive flag.
4. Marshal to XML via `JAXBContext` with formatted output enabled.
5. `data.setDataStream(new StringInputStream(xmlString))`.
6. Return `data`.

---

# 3. Configuration reference


## Directory

| Property | Value |
|----------|-------|
| **UI label** | Directory |
| **Tag** | `Directory` |
| **Type** | Path (directory) |
| **Default** | empty |
| **Required** | yes |

Directory to list files from.

## Recursive

| Property | Value |
|----------|-------|
| **UI label** | Recursive |
| **Tag** | `Recursive` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

When enabled, recursively lists files in subdirectories.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**JAXB serialization** -- output XML shape defined by `DirectoryListing` model class annotations.

**Formatted output** -- `jaxb.formatted.output` set to true for readable XML.

**No file filtering** -- lists all files; use downstream XSLT to filter if needed.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| File inventory | Use to discover files before batch processing with a forking listener |
| Large directories | Recursive listing on deep trees may be slow; consider targeted paths |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Directory Listing | `com/pilotfish/eip/modules/file/DirectoryListingProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |

*Deep-dive -- Directory Listing Processor -- 26R1.11 -- August 2026.*
