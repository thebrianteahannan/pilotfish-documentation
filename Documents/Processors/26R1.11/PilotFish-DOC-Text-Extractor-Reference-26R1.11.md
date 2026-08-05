---
title: "PilotFish DOC Text Extractor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **extracts plain text** from a Microsoft Word `.doc` file (legacy binary format). The extracted text replaces the transaction stream.

![At a glance (plain English)](../../_shared/overview-images/overview-doc-text-extractor.png){ width=95% }

- **Reads** binary `.doc` (Word 97-2003) format using Apache POI `WordExtractor`.
- **Supports** Word 6 / Word 95 format via `Word6Extractor` toggle.
- **Replaces** the transaction data stream with the extracted text.
- **Does not** handle `.docx` (OOXML) -- use a different processor for that.

\newpage

# Purpose

Deep dive into **DOC Text Extractor** (`DOCToTextProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.transform.DOCToTextProcessor` |
| Type string | `DOC Text Extractor` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. Conceptual model

```text
.doc binary stream
        |
        v
  DOC Text Extractor
        |
        +-- Word 97+ -> WordExtractor.getText()
        +-- Word 6/95 -> Word6Extractor.getText()
        |
        v
  Plain text stream
```

---

# 2. High-level behavior (`processData`)

1. Check **Expect Word 6 / Word 95 Input** flag.
2. If true: create `Word6Extractor` from data stream, call `getText()`.
3. If false: create `WordExtractor` from data stream, call `getText()`.
4. `data.setDataStream(new StringInputStream(result))`.
5. Return `data`.

---

# 3. Configuration reference


## Expect Word 6 / Word 95 Input

| Property | Value |
|----------|-------|
| **UI label** | Expect Word 6 / Word 95 Input |
| **Tag** | `EXPECT_WORD_6` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

Use Word6Extractor instead of WordExtractor for older .doc formats.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Binary .doc only** -- .docx (OOXML/ZIP-based) will fail with POI exceptions.

**getText() extracts all text** -- formatting, images, and tables are lost.

**Stream not closed explicitly** -- relies on GC to close the POI extractor.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| DOCX files | Use an XSLT or dedicated OOXML processor for .docx |
| Legacy documents | Enable Word 6 toggle for files from Word 6.0 or Word 95 |
| Encoding | Output is a Java String wrapped in StringInputStream; default platform encoding |


---

# 7. Source index

| Topic | Path |
|-------|------|
| DOC Text Extractor | `com/pilotfish/eip/modules/transform/DOCToTextProcessor.java` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |

*Deep-dive -- DOC Text Extractor Processor -- 26R1.11 -- August 2026.*
