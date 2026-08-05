---
title: "PilotFish FOP Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts XSL-FO XML** into various output formats (PDF, RTF, PostScript, PNG, TIFF, PCL, or plain text) using Apache FOP. The formatted output replaces the transaction stream.

![At a glance (plain English)](../../_shared/overview-images/overview-fop-processor.png){ width=95% }

- **Processes** XSL-FO formatted XML via Apache FOP.
- **Supports** PDF, RTF, TEXT, POSTSCRIPT, PNG, TIFF, and PCL output formats.
- **Optional** custom FOP configuration file.
- **Replaces** the transaction stream with the rendered output.

\newpage

# Purpose

Deep dive into **FOP Processor** (`XMLToPDFProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-imaging-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.imaging.XMLToPDFProcessor` |
| Type string | `FOP Processor` |
| Categories | `FILES` |

---

# 1. Conceptual model

```text
XSL-FO XML stream
        |
        v
  FOP Processor
        |
        +-- FopFactory + MIME type
        +-- Transformer.transform() through FOP handler
        |
        v
  PDF / RTF / image bytes -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Load default `fop.xconf` from classpath; override with custom config file if specified.
2. Create `FopFactory` from config URI.
3. Create `FOUserAgent` and output buffer.
4. Create `Fop` instance with MIME type matching configured **Convert to** format.
5. Create identity `Transformer`; transform data stream through FOP's `SAXResult` handler.
6. `data.setDataStream(new ByteArrayInputStream(out.toByteArray()))`.
7. Close output stream. Return `data`.

---

# 3. Configuration reference


## Convert to

| Property | Value |
|----------|-------|
| **UI label** | Convert to |
| **Tag** | `pdftype` |
| **Type** | Multiple choice |
| **Default** | PDF |
| **Required** | yes |

Output format: PDF, RTF, TEXT, POSTSCRIPT, PNG, TIFF, PCL.

## FOP Config File

| Property | Value |
|----------|-------|
| **UI label** | FOP Config File |
| **Tag** | `FOP_CONFIG` |
| **Type** | File |
| **Default** | empty |
| **Required** | no |

Path to custom FOP configuration file. Uses built-in fop.xconf if empty.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**XSL-FO required** -- input must be valid XSL-FO XML; raw XML or HTML will not render correctly.

**No ExecuteProcessor in own descriptor** -- creates fresh `ConfigurationDescriptor(true)` then adds parent's descriptor.

**Entire output buffered** -- `ByteArrayOutputStream` holds full rendered output in memory.

**Config file resolution** -- custom config resolved as File URI; relative paths relative to CWD.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| PDF generation | Pair with XSLT processor to transform XML to XSL-FO first |
| Custom fonts | Configure in custom `fop.xconf` file |
| Large documents | Monitor heap; FOP rendering can be memory-intensive |


---

# 7. Source index

| Topic | Path |
|-------|------|
| FOP Processor | `com/pilotfish/eip/modules/imaging/XMLToPDFProcessor.java` |
| Module JAR | `xcs-modules-imaging-1.0.1.jar` |

*Deep-dive -- FOP Processor Processor -- 26R1.11 -- August 2026.*
