---
title: "PilotFish HL7 Identification Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **scans the HL7 MSH header segment** and stores each field (sending application, message type, version, etc.) as a transaction attribute so that downstream logic can route or filter by HL7 message metadata.

![At a glance (plain English)](../../_shared/overview-images/overview-hl7-identification.png){ width=95% }

- **Finds** the first line starting with `MSH` in the transaction data.
- **Parses** up to 15 MSH fields using the detected field/sub-component delimiters.
- **Writes** each field to `com.pilotfish.hl7.message.*` attributes.
- **Leaves** the data stream intact (caches then resets).

\newpage

# Purpose

Deep dive into **HL7 Identification** (`HL7IdentificationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-hl7-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.hl7.HL7IdentificationProcessor` |
| Type string | `HL7 Identification` |
| Categories | HL7 |

---

# 1. Conceptual model

```text
HL7 message stream
        |
        v
  HL7 Identification Processor
        |
        +-- cache stream (preserves original)
        +-- scan for MSH line
        +-- detect delimiters at positions 3,4,6
        +-- splitEscaped -> 15 fields
        +-- Type = subcomponent[0] + "_" + subcomponent[1]
        +-- store com.pilotfish.hl7.message.* attributes
        |
        v
  Route continues with attributes set
```

---

# 2. High-level behavior (`processData`)

1. Cache the stream via `EIPCacheManager.getDefaultCache(data)` -> copy + close -> reset data stream.
2. Open a `BufferedReader` (UTF-8) over the cache.
3. Scan line-by-line for the first line starting with `"MSH"`.
4. If no MSH found -> log warning, return `data` unchanged.
5. If MSH shorter than 8 chars -> log "overly truncated" warning, return.
6. **Detect delimiters**: `fieldDelimiter = char(3)`, `subDelimiter = char(4)`, `escapeDelimiter = char(6)`.
7. `splitEscaped(mshSegment, fieldDelimiter, escapeDelimiter, 16)` -> 16 terms.
8. For the **Type** field (index 8): split on `subDelimiter` -> join first two as `"TYPE_TRIGGER"`.
9. Field 0 set to the field delimiter character itself.
10. Store up to 15 fields as `com.pilotfish.hl7.message.<ATTRIBUTE_NAME>`.

---

# 3. Configuration reference

This processor has **no module-specific options**.

## 3.1 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Transaction attributes

| Attribute key | MSH index | Example |
|---------------|-----------|---------|
| `com.pilotfish.hl7.message.FieldSeparator` | 0 | `\|` |
| `com.pilotfish.hl7.message.EncodingCharacters` | 1 | `^~\&` |
| `com.pilotfish.hl7.message.SendingApplication` | 2 | `LAB_APP` |
| `com.pilotfish.hl7.message.SendingFacility` | 3 | `HOSP` |
| `com.pilotfish.hl7.message.ReceivingApplication` | 4 | `EHR` |
| `com.pilotfish.hl7.message.ReceivingFacility` | 5 | `CLINIC` |
| `com.pilotfish.hl7.message.DateTime` | 6 | `20260804120000` |
| `com.pilotfish.hl7.message.Security` | 7 | (empty) |
| `com.pilotfish.hl7.message.Type` | 8 | `ADT_A01` |
| `com.pilotfish.hl7.message.ControlID` | 9 | `MSG00001` |
| `com.pilotfish.hl7.message.ProcessingID` | 10 | `P` |
| `com.pilotfish.hl7.message.Version` | 11 | `2.5.1` |
| `com.pilotfish.hl7.message.SequenceNumber` | 12 | (empty) |
| `com.pilotfish.hl7.message.ContinuationPointer` | 13 | (empty) |
| `com.pilotfish.hl7.message.AcceptAcknowledgmentType` | 14 | `AL` |

---

# 5. Known quirks and caveats

1. **First MSH wins** -- if the stream contains multiple MSH segments, only the first is parsed.
2. **Escape-aware split** -- the custom `splitEscaped` method honors the HL7 escape character.
3. **Type field concatenation** -- always joins sub-components 0 and 1 with `_` even if only one exists.
4. **UTF-8 assumed** -- the reader uses `StandardCharsets.UTF_8`; other encodings may misparse.
5. **Stream cached** -- the full message is copied to EIP cache before parsing.

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Route by message type | Use the `Type` attribute in conditional branching |
| Version filtering | Check `Version` attribute to select transformation maps |
| Multi-message batches | Fork first, then identify each message separately |

---

# 7. Source index

| Topic | Path |
|-------|------|
| HL7 Identification processor | `com/pilotfish/eip/modules/hl7/HL7IdentificationProcessor.java` |
| Module JAR | `xcs-modules-hl7-1.0.3.jar` |

*Deep-dive -- HL7 Identification Processor -- 26R1.11 -- August 2026.*
