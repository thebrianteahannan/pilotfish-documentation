---
title: "PilotFish JSON Formatting Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **reformats JSON data** -- either collapsing it to a single line (minified) or expanding it with indentation for readability. It parses and re-serializes the JSON using Jackson.

![At a glance (plain English)](../../_shared/overview-images/overview-json-formatting.png){ width=95% }

- **Collapsed** mode removes all excess whitespace and newlines.
- **Expanded** mode pretty-prints with 4-space indentation.
- **Validates** JSON structure during parse; invalid JSON throws an exception.

\newpage

# Purpose

Deep dive into **JSON Formatting** (`JSONFormattingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-json-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.json.JSONFormattingProcessor` |
| Type string | `JSON Formatting` |
| Help ID | `console.processor.JSONFormattingProcessor` |
| Categories | `WEB`, `JSON` |

---

# 1. High-level behavior (`processData`)

1. Read data stream into Jackson `ObjectMapper.readValue(inputStream, Object.class)`.
2. Check **OutputChoice**:
   - `Collapsed` -> `mapper.writer()` (compact).
   - `Expanded` -> `DefaultPrettyPrinter` with 4-space `DefaultIndenter` for both arrays and objects.
3. `writer.writeValueAsString(json)` -> convert to `InputStream` via `IOUtils.toInputStream`.
4. `data.setDataStream(result)`.
5. On `IOException`: throw `EIPException("Error formatting JSON string.")`.

---

# 2. Configuration reference

## 2.1 Output Format

| Property | Value |
|----------|-------|
| **UI label** | Output Format |
| **Tag** | `OutputChoice` |
| **Type** | Multiple choice |
| **Choices** | `Collapsed`, `Expanded` |
| **Default** | `Expanded` |
| **Tooltip** | Specifies the JSON output format. 'Expanded' is more human-readable, while 'Collapsed' removes all excess newline and indent characters. |

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Full parse-reserialize** -- not a streaming formatter; entire JSON tree is loaded into memory.
2. **Object type detection** -- Jackson auto-detects arrays vs objects; output type matches input.
3. **Encoding** -- `IOUtils.toInputStream` uses platform default encoding; consider UTF-8 payloads.
4. **Invalid JSON fails fast** -- any parse error becomes an `EIPException`.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Minify for transport | Use Collapsed before HTTP/MQ transport to reduce payload size |
| Debug readability | Use Expanded during development/testing |
| Large JSON | Monitor heap for documents > 100 MB |

---

# 6. Source index

| Topic | Path |
|-------|------|
| JSON Formatting processor | `com/pilotfish/eip/modules/json/JSONFormattingProcessor.java` |
| Module JAR | `xcs-modules-json-1.0.1.jar` |

*Deep-dive -- JSON Formatting Processor -- 26R1.11 -- August 2026.*
