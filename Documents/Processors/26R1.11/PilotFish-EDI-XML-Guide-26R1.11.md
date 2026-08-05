---
title: "PilotFish EDI XML Guide -- Deep Dive (26R1.11)"
author: "Derived from decompiled eip.war.hs.26R1.11 + Sandbox demos"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

**EDI XML is PilotFish's XML dialect for X12.** Raw `ISA*...*~` text becomes a nested document you can map with XSLT, validate with SNIP rules, and render back into EDI. It is not ASC X12's own schema, not HL7 CDA, and not a generic "any EDI" XML — it is the shape produced and consumed by `EDIToXMLTransformer` / `XMLtoEDITransformer`.

![At a glance (plain English)](../../_shared/overview-images/overview-edi-xml.png){ width=95% }

- **Root** is usually `<XCSData>` with `<Interchange>` / `<Group>` / `<Transaction>` (modern format).
- **Loops** are `Loop_2000A`-style wrappers; they do not emit EDI segments themselves.
- **Segments** are tags named like the X12 ID (`NM1`, `CLM`); elements are `NM101`, composites use `CLM05` / `CLM05_1`.
- **Two dialects** exist (modern vs legacy); XML→EDI autodects via presence of `<ediroot>`.

\newpage

# Purpose

This guide explains **how EDI XML is shaped and used** in **`eip.war.hs.26R1.11`**: envelope hierarchy, modern vs legacy tags, segment/composite rules, delimiter attributes, XSLT authoring patterns, SNIP/Identification relationships, and Sandbox examples. Companion to:

- `PilotFish-EDI-Transformation-Reference-26R1.11.md`
- `PilotFish-EDI-Identification-Reference-26R1.11.md`
- `PilotFish-EDI-SNIP-Validation-Reference-26R1.11.md`

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-format-edi-1.0.10.jar` |
| EDI → XML | `com.pilotfish.eip.modules.transform.EDIToXMLTransformer` |
| XML → EDI | `com.pilotfish.eip.modules.transform.XMLtoEDITransformer` |
| Tag sets | `EdiNewXMLTags` / `EdiLegacyXMLTags` |
| Envelopes | `EdiNewEnvelope` / `EdiOldEnvelope` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../transform/` |

> Derived from CFR decompile plus Sandbox demo `edi-837-snip-sqlserver` (claim → EDI XML → X12 / SNIP).

---

# 1. Mental model

```text
Raw X12 (optional: EDI Identification on raw text)
        |
        v
 EDI Transformation — "EDI to XML"
        |
        v
 EDI XML (XCSData / Interchange / Group / Transaction / Loop_* / SEGnn)
        |
        +---> XSLT map / enrich / split
        +---> EDI SNIP Validation (XPath on EDI XML)
        |
        v
 EDI Transformation — "XML to EDI"
        |
        v
 Raw X12 again (ISA/GS from envelope attrs; body from segment tags)
```

**Key idea:** SNIP and most healthcare maps operate on **EDI XML**, not raw ISA text. Identification is the opposite — it wants **raw EDI** and leaves the stream unchanged.

---

# 2. Two formats (autodetect on XML → EDI)

`XMLtoEDITransformer.checkXMLVersion` looks for any `<ediroot>` element:

| Detection | Envelope class | Tag set |
|-----------|----------------|---------|
| No `<ediroot>` | `EdiNewEnvelope` | `EdiNewXMLTags` (**modern / default**) |
| Has `<ediroot>` | `EdiOldEnvelope` | `EdiLegacyXMLTags` (**legacy**) |

EDI → XML chooses modern vs legacy from processor option **`USE_LEGACY_FORMAT`** (default false on new routes). Do not mix formats mid-route without an explicit rewrite.

## 2.1 Modern tag names (`EdiNewXMLTags`)

| Role | Tag / prefix |
|------|----------------|
| Document root | `XCSData` |
| Interchange | `Interchange` |
| Sender / receiver | `SenderId`, `ReceiverId` (+ `Qualifier` attr) |
| Functional group | `Group` |
| Transaction set | `Transaction` |
| Loop wrapper | `Loop_` + loop id (e.g. `Loop_2000A`) |
| Segment | X12 segment ID as element name (`BHT`, `NM1`, …) |
| Simple element | `SEG` + two-digit index (`NM101`) |
| Composite / sub-el | Parent `CLM05`; children `CLM05_1`, `CLM05_2`, … |
| Ignored on write-back | `SE`, `ValidationError`, `ValidationErrors` |

## 2.2 Legacy tag names (`EdiLegacyXMLTags`)

| Role | Tag / prefix |
|------|----------------|
| Root | `ediroot` (often still under / with `XCSData` in older samples) |
| Interchange / group / tx | lowercase `interchange`, `group`, `transaction` |
| Loop wrapper | `LOOP_` + loop id |
| Segment / element | often generic `segment` / `element` with ids in attributes (legacy write path) |

Prefer **modern** for new maps unless you must match old eiConsole projects.

---

# 3. Document skeleton (modern)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<XCSData>
  <Interchange AuthorizationQual="00" AuthorizationInfo="          "
               SecurityQual="00" SecurityInfo="          "
               Date="250715" Time="1200"
               StandardsId="^" Version="00501" ControlNumber="000005001"
               AckRequested="0" TestIndicator="T"
               ElementDelim="*" SubElementDelim=":"
               RepetitionDelim="^" SegmentDelim="~">
    <SenderId Qualifier="ZZ">SENDERID</SenderId>
    <ReceiverId Qualifier="ZZ">RECEIVERID</ReceiverId>
    <Group GroupType="HC" ApplSender="SENDERID" ApplReceiver="RECEIVERID"
           Date="20250715" Time="1200" ControlNumber="5001"
           StandardCode="X" StandardVersion="005010X222A1">
      <Transaction DocType="837" ControlNumber="5001"
                   StandardVersion="005010X222A1">
        <!-- Prefer an explicit ST for valid outbound X12 (see quirks) -->
        <ST>
          <ST01>837</ST01>
          <ST02>5001</ST02>
          <ST03>005010X222A1</ST03>
        </ST>
        <BHT>
          <BHT01>0019</BHT01>
          <BHT02>00</BHT02>
          <!-- ... -->
        </BHT>
        <Loop_1000A>
          <NM1>
            <NM101>41</NM101>
            <NM102>2</NM102>
            <NM103>BILLING SERVICE</NM103>
            <NM108>46</NM108>
            <NM109>AB123</NM109>
          </NM1>
        </Loop_1000A>
        <!-- Loop_2000A / Loop_2000B / Loop_2300 / Loop_2400 ... -->
      </Transaction>
    </Group>
  </Interchange>
</XCSData>
```

### Envelope fields that matter on XML → EDI

**Interchange attributes → ISA** (via `EdiNewEnvelope.buildIsaSegment`): auth/security quals and free-text, `Date`, `Time`, `StandardsId` (ISA11 / repetition hint), `Version` (ISA12), `ControlNumber` (ISA13), `AckRequested`, `TestIndicator`, plus `SenderId`/`ReceiverId` text and `Qualifier`.

**Group attributes → GS**: `GroupType`, `ApplSender`, `ApplReceiver`, `Date`, `Time`, `ControlNumber`, `StandardCode`, `StandardVersion`.

**Transaction attributes**: `DocType` / `ControlNumber` / `StandardVersion` feed **legacy** ST synthesis. On **modern** paths those attributes alone do **not** emit ST (see §7).

**Delimiter attributes** on `Interchange` (used when Transform to EDI has **Use Provided Delimiters if Available**):

| Attribute | Meaning |
|-----------|---------|
| `ElementDelim` | Element separator (`*`) |
| `SubElementDelim` | Component separator (`:`) |
| `RepetitionDelim` | Repetition separator (`^`) |
| `SegmentDelim` | Segment terminator (`~`) |

EDI → XML also copies discovered delimiters onto **transaction attributes** (`EDITransformationModule.*Delimiter`) for round-trip pipelines.

---

# 4. Segments, elements, composites, loops

## 4.1 Segment emission (XML → EDI)

For each non-loop child of a `Transaction` or `Loop_*`:

1. Element name (stripped of `_friendly` suffix form) becomes the segment ID written to the stream (`NM1`, `CLM`, …).
2. Child element names must parse as `SEGnn` (or `SEG_nn` after cleanup). Missing index positions are padded with empty slots (extra `*`).
3. Text tags `SE`, `ValidationError`, `ValidationErrors` are skipped.
4. Special case: `BIN` encodes binary content via `BIN01` / `BIN02` (Base64 handling in the transformer).

Loop nodes are identified by name prefix **`Loop`** (`getLoopPrefixTag()` returns `"Loop"`; modern wrappers are `Loop_…`). Loops recurse — they never write a segment of their own.

## 4.2 Composites

Two supported shapes (modern):

```xml
<!-- Indexed sub-elements (common in Sandbox / SNIP XML) -->
<CLM05>
  <CLM05_1>11</CLM05_1>
  <CLM05_2>B</CLM05_2>
  <CLM05_3>1</CLM05_3>
</CLM05>

<!-- Legacy-style composite=yes + Sequence attrs also supported on subelements -->
```

Sub-indexes join with the configured **sub-element delimiter**. Gaps in `_N` numbering insert empty components.

## 4.3 Friendly names and SegIdx (EDI → XML options)

When EDI Transformation runs **EDI to XML** with enhancements:

| Option | Effect on XML |
|--------|----------------|
| Friendly Naming = None | Segment/element tags stay X12 IDs |
| Add as attributes | Friendly labels on attributes (maps often use `@FriendlyName` / similar) |
| Add to element name | Alters tag names — **XML→EDI strips `_…` suffix patterns**; keep maps aware |
| Segment indexing | Adds `SegIdx` (see `EdiXMLTags.INDEX_ATTR`) for ordered XPath |

Enhanced context + X12 table data drives correct `Loop_*` wrapping. Without table data, loop structure degrades.

---

# 5. Relationship to other EDI processors

| Processor | Input | Output / side effect |
|-----------|-------|----------------------|
| **EDI Identification** | Raw X12 | Same raw stream + envelope **attributes** |
| **EDI Transformation** (EDI→XML) | Raw X12 | EDI XML (+ delimiter attrs) |
| **EDI SNIP Validation** | EDI XML | Same XML (default) + `com.pilotfish.edi.validation.results`, or results as body |
| **EDI Transformation** (XML→EDI) | EDI XML | Raw X12 |

Typical inbound healthcare route:

1. Identification (optional routing labels)
2. EDI → XML
3. SNIP Validation and/or XSLT
4. Downstream (DB, ACK, further transforms)

Typical outbound claim build (Sandbox):

1. SQL / SQL-XML produces claim XML
2. XSLT builds modern EDI XML (`transform-claim-to-edi-xml.xslt`)
3. Optional SNIP on that XML
4. XML → EDI for payers / files

---

# 6. XSLT patterns

## 6.1 Prefer local-name (and tolerant case)

Generated XML is usually PascalCase (`Interchange`, `Transaction`). Some docs/path snippets use lowercase. Prefer:

```xpath
//*[local-name()='CLM']/*[local-name()='CLM01']
```

or match both Cascades as the Sandbox claim XSLT does for SQLXML column tags.

## 6.2 Build outbound EDI XML from application XML

Pattern used by Sandbox `edi-837-snip-sqlserver`:

```text
Database Polling (SQLXML CLAIM row)
        |
        v
 XSLT → <XCSData><Interchange …><Group>…<Transaction>…
        |
        v
 EDI Transformation (XML to EDI)
```

Sketch (abbreviated from demo):

```xml
<xsl:template match="/">
  <XCSData>
    <Interchange ElementDelim="*" SubElementDelim=":"
                 RepetitionDelim="^" SegmentDelim="~"
                 ControlNumber="{$isa13}" Version="00501" …>
      <SenderId Qualifier="ZZ">PILOTFISHDEMO</SenderId>
      <ReceiverId Qualifier="ZZ"><xsl:value-of select="$payerId"/></ReceiverId>
      <Group GroupType="HC" StandardVersion="005010X222A1" …>
        <Transaction DocType="837" ControlNumber="{$ctrl}" …>
          <ST><ST01>837</ST01><ST02><xsl:value-of select="$ctrl"/></ST02>
              <ST03>005010X222A1</ST03></ST>
          <BHT>…</BHT>
          <Loop_1000A>…</Loop_1000A>
          <Loop_2000B>
            <Loop_2300>
              <CLM>
                <CLM01><xsl:value-of select="$claimNumber"/></CLM01>
                <CLM05>
                  <CLM05_1><xsl:value-of select="$pos"/></CLM05_1>
                  <CLM05_2>B</CLM05_2>
                  <CLM05_3>1</CLM05_3>
                </CLM05>
              </CLM>
              <Loop_2400>…</Loop_2400>
            </Loop_2300>
          </Loop_2000B>
        </Transaction>
      </Group>
    </Interchange>
  </XCSData>
</xsl:template>
```

Enable **Use Provided Delimiters if Available** on XML→EDI so Interchange delimiter attrs win over processor defaults.

## 6.3 Map after EDI → XML

Keep XPaths anchored under `Transaction` / `Loop_*`. When segment indexing is on, `SegIdx` helps pick the Nth `NM1` without brittle positional predicates alone.

## 6.4 SNIP-oriented XPath

SNIP rules ship as XPath against **modern-style** trees (`//Loop_2300/CLM/...`). Validation expects EDI XML already produced by EDI Transformation (or an XSLT that emits the same shape).

---

# 7. Quirks and traps

1. **Not a public ASC schema** — Element names follow PilotFish’s tag sets and X12 table metadata, not an XSD you download from X12.org.
2. **Modern ST is not auto-built** — `processSet` calls `buildStSegment` only when **legacy** XML is detected. For modern `XCSData`, include an explicit `<ST>…</ST>` (or you get GS…body…SE without ST). SE is **always** synthesized; a body `<SE>` is ignored.
3. **SE segment count** — Engine writes `SE*`(`bodyLineCount + 1`)*`control`. Mentally treat the `+1` as accounting for ST/SE pairing; missing ST still emits SE with that formula — fix maps rather than trusting counts after incomplete ST.
4. **Format mix-ups** — Legacy `LOOP_` / `ediroot` vs modern `Loop_` / `XCSData` break both reverse transform and SNIP XPaths.
5. **Case sensitivity** — Tag names are case-sensitive in the DOM; XPath without `local-name()` fails on case drift.
6. **Empty elements** — Omit unused trailing elements when possible; gaps in required indexes still emit empty `*` slots when partial indices exist.
7. **Friendly-name tag mutation** — “Add to element name” changes tags; reverse transform cleanup is incomplete for arbitrary suffixes — prefer attributes for mapping.
8. **Identification before transform** — Running Identification after EDI→XML does not see ISA text.
9. **Table data / trial expiry** — Loop wrapping and code defs need enhanced context + valid 4010/5010 directories on the server.
10. **Demo shortcut** — Sandbox `transform-claim-to-edi-xml.xslt` historically starts the transaction body at `BHT` (no `ST`). Treat that as a demo omission; add `<ST>` for production XML→EDI.

---

# 8. Worked example (Sandbox claim snippet)

Inbound-shaped EDI XML after mapping (from demo output under `edi-837-snip-sqlserver/output/claims/`), abbreviated:

```xml
<XCSData>
  <Interchange … ElementDelim="*" SegmentDelim="~" …>
    <SenderId Qualifier="ZZ">…</SenderId>
    <ReceiverId Qualifier="ZZ">…</ReceiverId>
    <Group GroupType="HC" StandardVersion="005010X222A1" …>
      <Transaction DocType="837" ControlNumber="5001" …>
        <ST>
          <ST01>837</ST01>
          <ST02>5001</ST02>
          <ST03>005010X222A1</ST03>
        </ST>
        <BHT>…</BHT>
        <Loop_2000A>
          <HL>…</HL>
          <Loop_2010AA>
            <NM1>
              <NM101>85</NM101>
              <NM102>2</NM102>
              <NM103>…</NM103>
              <NM108>XX</NM108>
              <NM109>…</NM109>
            </NM1>
            <N3><N301>…</N301></N3>
            <N4><N401>…</N401><N402>…</N402><N403>…</N403></N4>
          </Loop_2010AA>
        </Loop_2000A>
        <Loop_2000B>
          <Loop_2300>
            <CLM>
              <CLM01>CLM-5001</CLM01>
              <CLM02>140.55</CLM02>
              <CLM05>
                <CLM05_1>11</CLM05_1>
                <CLM05_2>B</CLM05_2>
                <CLM05_3>1</CLM05_3>
              </CLM05>
            </CLM>
            <Loop_2400>
              <LX><LX01>1</LX01></LX>
              <SV1>
                <SV101>
                  <SV101_1>HC</SV101_1>
                  <SV101_2>99213</SV101_2>
                </SV101>
                <SV102>140.55</SV102>
              </SV1>
            </Loop_2400>
          </Loop_2300>
        </Loop_2000B>
      </Transaction>
    </Group>
  </Interchange>
</XCSData>
```

Reverse transform walks each `Interchange`, emits ISA/IEA and nested GS/GE, then body segments in document order.

---

# 9. Operational recommendations

| Goal | Guidance |
|------|----------|
| New maps | Modern `XCSData` + enhanced context + 5010 table data |
| Outbound X12 | Explicit `<ST>`; let engine write `SE`; set Interchange delimiter attrs |
| Round trip | Keep delimiter attrs (XML) and/or `UseProvidedDelimiters` |
| SNIP | Validate **after** EDI→XML (or after XSLT that emits the same shape) |
| XPath maps | Prefer `local-name()`; use `SegIdx` when indexing is enabled |
| Legacy routes | Isolate `ediroot` / `LOOP_` trees; convert once rather than dual-format |

---

# 10. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|------|
| XML → EDI | `com/pilotfish/eip/modules/transform/XMLtoEDITransformer.java` |
| EDI → XML | `com/pilotfish/eip/modules/transform/EDIToXMLTransformer.java` |
| Module | `com/pilotfish/eip/modules/transform/edi/EDITransformationModule.java` |
| Modern tags | `.../transform/edi/EdiNewXMLTags.java` |
| Legacy tags | `.../transform/edi/EdiLegacyXMLTags.java` |
| Modern envelope | `com/pilotfish/eip/modules/transform/EdiNewEnvelope.java` |
| SNIP XPaths (examples) | `.../transform/edi/validation/EdiBalancingValidations.java` |

Sandbox reference:

```text
Clients/Demos/edi-837-snip-sqlserver/
  eip-root/.../routes/2 - Generate 837 And SNIP/transform-claim-to-edi-xml.xslt
  output/claims/*_edi.xml
```

---

# 11. See also

- `Documents/Processors/26R1.11/PilotFish-EDI-Transformation-Reference-26R1.11.md`
- `Documents/Processors/26R1.11/PilotFish-EDI-Identification-Reference-26R1.11.md`
- `Documents/Processors/26R1.11/PilotFish-EDI-SNIP-Validation-Reference-26R1.11.md`
- `Documents/Listeners/26R1.11/PilotFish-SQL-XML-Guide-26R1.11.md` (claim poll → EDI XML pipeline)

---

*Guide derived from WAR decompile and Sandbox demos -- EDI XML -- 26R1.11 -- August 2026.*
