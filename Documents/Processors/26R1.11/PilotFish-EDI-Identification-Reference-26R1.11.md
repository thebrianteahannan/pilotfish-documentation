---
title: "PilotFish EDI Identification Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **label maker for EDI envelopes**. An inbound X12 message arrives as raw text. This processor reads the outer envelope pieces (ISA, GS, ST, and their trailers), copies the important fields into named transaction attributes, and counts how many groups and transactions are inside -- without changing the message itself.

![At a glance (plain English)](../../_shared/overview-images/overview-edi-identification.png){ width=95% }

- **Reads** a raw X12 EDI stream starting at the ISA segment.
- **Extracts** delimiters and key envelope fields into attributes.
- **Counts** GS (functional groups) and ST (transactions).
- **Restores** the original EDI bytes so later stages still see the full message.

\newpage

# Purpose

This document is a **deep dive** into the **EDI Identification** processor as shipped in **`eip.war.hs.26R1.11`**: how it scans raw X12 EDI, discovers delimiters from the fixed-width ISA, writes envelope field attributes, tallies GS/ST counts, and returns the transaction with its original stream restored.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-format-edi-1.0.10.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.transform.edi.EdiIdentificationProcessor` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../EdiIdentificationProcessor.java` |
| Processor type string | `EDI Identification` |
| Description | `Creates transaction attributes for key segments for the provided EDI message` |

**Dialect guide (after transform):** `PilotFish-EDI-XML-Guide-26R1.11.md` — XML shape once EDI Transformation runs (Identification itself uses **raw** X12).

**Related EDI stack (same WAR / JAR):**

| Class | Role |
|-------|------|
| `EdiIdentificationProcessor` | Envelope attribute extraction (this doc) |
| `EDITransformationProcessor` / `EDIToXMLTransformer` | EDI text <-> XML |
| `EdiSNIPValidationProcessor` | SNIP validation on EDI XML |
| `EdiValidationProcessor` | EDI validation processor |
| `EdiForkingModule` | Split / fork EDI content |
| `Edi999GenerationProcessor` | Generate 999 acknowledgment XML |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `processData`. This class defines **no module-specific configuration items** -- only the inherited AbstractProcessor conditional-execution flag.

---

# 1. Conceptual model

EDI Identification is a **read-only enrichment** step for **raw X12 text** (not EDI XML). It:

1. Buffers the entire transaction stream into the EIP default cache.
2. Parses character-by-character with a small state machine.
3. Discovers delimiters from the ISA segment (fixed 106-character layout).
4. Writes attributes for ISA fields and later envelope segments (`GS`, `ST`, `SE`, `GE`, `IEA`).
5. Increments counters for each `GS` and `ST`.
6. Re-opens the cached stream as the transaction data so downstream stages still receive the original EDI.

```text
Raw EDI stream
     |
     v
 EIPCacheManager default Cache  <--- full copy of bytes
     |
     +-- InputStreamReader (UTF-8) --> state machine parse
     |                                      |
     |                                      v
     |                         attributes: delimiters, ISA**, GS**, ST**, ...
     |                         attributes: ST.Count, GS.Count
     |
     +-- cache.getInputStream() --> data.setDataStream(...)  (restored)
```

It does **not** validate SNIP levels, convert to XML, or fork transactions.

---

# 2. High-level behavior (`processData`)

From decompiled `EdiIdentificationProcessor.processData`:

1. **Cache the payload**
   - `EIPCacheManager.getInstance().getDefaultCache(data.getDataStream().available())`
   - `IOUtils.copyAndClose(data.getDataStream(), cache.getOutputStream())`
   - Failure -> `EIPException("Unable to copy transaction contents into cache")`
2. **Open a UTF-8 reader** on `cache.getInputStream()`
   - Failure -> `EIPException("Error initializing reader for EDI stream")`
3. **Initialize parse state**
   - State = `LEADING_WHITESPACE`
   - Default delimiters (overwritten after ISA): field `*`, repetition `^`, subcomponent `:`, segment `~`
   - Counters: `transactionCount = 0`, `groupCount = 0`
   - `isaSegment` builder capacity hint 106; `segment` builder for post-ISA segments
4. **Read loop** (`char[2048]` buffer)
   - On each character, advance the state machine (section 3).
   - Read I/O failure -> `EIPException("Error reading contents from EDI stream")`
5. **On EOF**
   - Set `com.pilotfish.EDI.ST.Count` = `transactionCount` (`Long`)
   - Set `com.pilotfish.EDI.GS.Count` = `groupCount` (`Long`)
   - Close reader (failure -> close error)
   - `data.setDataStream(cache.getInputStream())` and **return** the same `TransactionData`
   - Reset failure -> `EIPException("Error resetting transaction contents to raw EDI")`

Entry point always returns the same `TransactionData` instance on success, with attributes enriched and stream restored from cache.

---

# 3. Parsing state machine

Private enum `ParsingState`:

| State | Meaning |
|-------|---------|
| `LEADING_WHITESPACE` | Skip whitespace before the ISA |
| `READING_ISA` | Accumulate exactly 106 ISA characters |
| `NEXT_WHITESPACE` | Skip whitespace between segments |
| `NEXT_SEGMENT` | Accumulate characters until the segment delimiter |

## 3.1 Leading whitespace -> ISA

- While in `LEADING_WHITESPACE`, whitespace characters are ignored.
- First non-whitespace character switches state to `READING_ISA` **and the same character is then processed as ISA content** (fall-through in the same iteration).

## 3.2 Reading the ISA (fixed 106 characters)

While `isaSegment.length() < 106`, each character is appended.

When length is already 106, the **current** character is **not** part of the ISA (it is the first character after the ISA segment terminator). On that iteration the processor:

1. Verifies `isaSegment[0..2] == "ISA"`; otherwise throws  
   `EIPException("Starting segment must be \"ISA\"; encountered \"...\")`.
2. Reads delimiters from fixed positions in the 106-char ISA string:

| Delimiter | Index in ISA string | Attribute |
|-----------|---------------------|-----------|
| Field | `charAt(3)` | `com.pilotfish.EDI.FieldDelimiter` (`Character`) |
| Repetition | `charAt(82)` | `com.pilotfish.EDI.RepetitionDelimiter` (`Character`) |
| Sub-component | `charAt(104)` | `com.pilotfish.EDI.SubComponentDelimiter` (`Character`) |
| Segment | `charAt(105)` | `com.pilotfish.EDI.SegmentDelimiter` (`Character`) |

3. Builds `cleanIsaString = isaSegment.substring(0, 105)` (drops the segment terminator at index 105).
4. Splits on the field delimiter and, for each field index `s` from **1** through `fields.length - 1`, sets:

   `com.pilotfish.EDI.ISA` + zero-padded two-digit index when `s < 10`, else unpadded  
   Examples: `com.pilotfish.EDI.ISA01`, `com.pilotfish.EDI.ISA06`, `com.pilotfish.EDI.ISA13`, `com.pilotfish.EDI.ISA16`.

5. Sets state to `NEXT_WHITESPACE`, then the **same** post-ISA character continues through the whitespace / next-segment logic below.

**Nuance:** Defaults (`*`, `^`, `:`, `~`) are only used until ISA completes. If the stream ends before 106 ISA characters are collected, delimiter/ISA attributes are never written; counts are still set to `0` at EOF.

## 3.3 Subsequent segments

- `NEXT_WHITESPACE`: skip whitespace; first non-whitespace -> `NEXT_SEGMENT`.
- `NEXT_SEGMENT`: append characters until `buffer[i] == segmentDelimiter`.
  - On delimiter: split the accumulated segment text on the field delimiter.
  - If `fields[0]` is an envelope segment name (`GS`, `ST`, `SE`, `GE`, `IEA` via `isEnvelopeSegment`):
    - For each field `s >= 1`, set  
      `com.pilotfish.EDI.{SEG}{nn}` (same zero-pad rule as ISA).
    - If segment is `ST`, increment `transactionCount`.
    - If segment is `GS`, increment `groupCount`.
  - Clear the segment builder; return to `NEXT_WHITESPACE`.
  - Non-envelope segments (e.g. `BHT`, `NM1`, `CLM`) are **ignored** for attribute output.

**Incomplete final segment:** if EOF arrives without a trailing segment delimiter, the leftover buffer is discarded (no attributes / no count bump for that fragment).

---

# 4. Configuration reference

`EdiIdentificationProcessor` does **not** override `getConfigurationDescriptor()`. The only configuration items are inherited from `AbstractProcessor`.

## 4.1 Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Localized `AbstractProcessor.ConditionalExecution.label` |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean |
| **Default** | `true` |
| **Tab** | `CONDITIONAL_EXECUTION` |
| **Tooltip** | Localized `AbstractProcessor.ConditionalExecution.tooltip` |

**Nuances:**

- `isExecute(TransactionData)` returns the boolean value of `ExecuteProcessor` when present; otherwise `true`.
- When conditional execution evaluates false, the framework skips `processData` -- no attributes, no stream caching.
- There is no charset, segment-filter, or "first ST only" option in this WAR build; behavior is fixed in code.

---

# 5. Transaction attributes produced

## 5.1 Delimiters

| Attribute key | Type | When set |
|---------------|------|----------|
| `com.pilotfish.EDI.FieldDelimiter` | `Character` | After complete ISA |
| `com.pilotfish.EDI.RepetitionDelimiter` | `Character` | After complete ISA |
| `com.pilotfish.EDI.SubComponentDelimiter` | `Character` | After complete ISA |
| `com.pilotfish.EDI.SegmentDelimiter` | `Character` | After complete ISA |

## 5.2 Counts (always at EOF on successful read)

| Attribute key | Type | Meaning |
|---------------|------|---------|
| `com.pilotfish.EDI.ST.Count` | `Long` | Number of `ST` segments seen |
| `com.pilotfish.EDI.GS.Count` | `Long` | Number of `GS` segments seen |

## 5.3 Envelope field attributes

Pattern: `com.pilotfish.EDI.` + segment ID + element index.

| Segment | Example keys | Notes |
|---------|--------------|-------|
| `ISA` | `com.pilotfish.EDI.ISA01` … | From fixed ISA string (terminator stripped before split) |
| `GS` | `com.pilotfish.EDI.GS01`, `GS02`, … | Last GS wins per key |
| `ST` | `com.pilotfish.EDI.ST01`, `ST02`, … | Last ST wins per key; also increments ST.Count |
| `SE` | `com.pilotfish.EDI.SE01`, … | Trailer; last wins |
| `GE` | `com.pilotfish.EDI.GE01`, … | Trailer; last wins |
| `IEA` | `com.pilotfish.EDI.IEA01`, … | Trailer; last wins |

**Naming rule for element index `s`:**

- `s < 10` -> zero-padded two digits (`01` … `09`)
- `s >= 10` -> decimal without pad (`10`, `11`, …)

Element `00` / segment ID itself is never stored as an attribute (loop starts at `s = 1`).

---

# 6. Worked examples

## 6.1 Single transaction interchange

Input (conceptual; `~` segment terminator, `*` field separator):

```text
ISA*00*          *00*          *ZZ*SENDER         *ZZ*RECEIVER       *260724*1200*^*00501*000000001*0*P*:~
GS*HC*SENDER*RECEIVER*20260724*1200*1*X*005010X222A1~
ST*837*0001*005010X222A1~
... detail segments ...
SE*n*0001~
GE*1*1~
IEA*1*000000001~
```

After the processor (illustrative):

| Attribute | Typical value |
|-----------|---------------|
| `com.pilotfish.EDI.FieldDelimiter` | `*` |
| `com.pilotfish.EDI.SegmentDelimiter` | `~` |
| `com.pilotfish.EDI.ISA06` | `SENDER` (padded as in stream) |
| `com.pilotfish.EDI.ISA08` | `RECEIVER` |
| `com.pilotfish.EDI.GS01` | `HC` |
| `com.pilotfish.EDI.ST01` | `837` |
| `com.pilotfish.EDI.ST02` | `0001` |
| `com.pilotfish.EDI.GS.Count` | `1` |
| `com.pilotfish.EDI.ST.Count` | `1` |

Transaction data stream still contains the full original EDI.

## 6.2 Multiple ST segments -- last wins for field keys

If one interchange contains `ST*270*0001` then later `ST*271*0002`:

- `com.pilotfish.EDI.ST.Count` = `2`
- `com.pilotfish.EDI.ST01` = `271` (last ST)
- `com.pilotfish.EDI.ST02` = `0002` (last ST)

Use the count attributes (or a forking module) when you need per-transaction identity for every ST, not only the last.

## 6.3 Non-ISA payload

If the first 106 non-leading-whitespace characters do not begin with `ISA`, the processor throws and the route's error handling applies. Empty / whitespace-only streams complete with counts `0` and no delimiter attributes.

---

# 7. Known quirks and caveats

1. **No module-specific options** -- charset is hard-coded to **UTF-8**; cannot select encoding in the UI.
2. **Last envelope segment wins** for per-field attributes when multiple `GS`/`ST`/`SE`/`GE`/`IEA` appear; only counts accumulate.
3. **Detail segments ignored** -- only envelope names in `isEnvelopeSegment` produce attributes.
4. **ISA must be exactly 106 characters** in the accumulator before delimiters/fields are published; truncated ISA at EOF yields no ISA attributes.
5. **`InputStream.available()`** is only a cache sizing hint when creating the default cache; it is not a full-length guarantee.
6. **Original stream is consumed** into cache; restoration depends on `cache.getInputStream()`. Callers must not assume the pre-processor stream object remains open/usable.
7. **Whitespace between segments** is skipped; whitespace **inside** a segment body is kept as part of field values (important for fixed-width ISA pads).
8. **Default delimiters** (`* ^ : ~`) exist only as pre-ISA locals; they are never written to attributes unless the ISA actually contains those characters at the fixed positions.
9. **Not an XML processor** -- feed raw EDI text. EDI XML from a prior transform will not match the ISA state machine expectations.
10. **H2 `IOUtils.copyAndClose`** is used for the cache copy (dependency visible in the decompiled imports).

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Route design | Place early after ingest (Directory / AS2 / etc.) and before branching that needs ISA/GS/ST attributes |
| Multi-ST files | Prefer `ST.Count` / forking; do not assume `ST01` is the first transaction type |
| Downstream XML | Keep Identification on the raw stream; run EDI-to-XML afterward if needed |
| Error handling | Trap non-ISA starts; bad envelopes fail fast with a clear `EIPException` |
| Conditional skip | Use `ExecuteProcessor` when only some routes need envelope metadata |
| Attribute consumers | Reference the stable `com.pilotfish.EDI.*` keys in XPath/scripts/routing conditions |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|------|
| EDI Identification processor | `com/pilotfish/eip/modules/transform/edi/EdiIdentificationProcessor.java` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-format-edi-1.0.10.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-format-edi-1.0.10.jar
  -> CFR decompile
  -> Documents/Processors/26R1.11/PilotFish-EDI-Identification-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- EDI Identification Processor -- 26R1.11 -- July 2026.*
