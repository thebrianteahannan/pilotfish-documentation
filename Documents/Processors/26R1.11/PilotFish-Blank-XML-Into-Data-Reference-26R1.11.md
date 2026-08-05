---
title: "PilotFish Blank XML Into Data Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **replaces the transaction body with a minimal blank XML document** (`<blank />`) -- useful as a starting point for routes that build their payload from attributes or transforms.

![At a glance (plain English)](../../_shared/overview-images/overview-blank-xml-into-data.png){ width=95% }

- **Sets** transaction data to `<blank />`.
- **Discards** the previous transaction body.
- **No configuration** beyond conditional execution.
- **Provides** a valid XML seed for downstream processors.

\newpage

# Purpose

Deep dive into **Blank XML Into Data** (`BlankXMLIntoDataProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.BlankXMLIntoDataProcessor` |
| Processor type string | `Blank XML Into Data` |
| Categories | `XML` |

---

# 1. High-level behavior (`processData`)

1. Set transaction data stream to StringInputStream containing `<blank />`.
2. Return data.
3. On exception -> throw EIPException.

---

# 2. Configuration reference

## 3.1 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

No additional configuration items.

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Fixed content** -- always produces exactly `<blank />`; not configurable.
2. **Self-closing tag** -- valid XML but no root element name customization.
3. **Prior stream discarded** -- previous data is lost (not closed explicitly).
4. **Lightweight** -- no parsing, caching, or I/O beyond string wrapping.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Seed document | Use when route builds content from attributes/transforms |
| Null trigger routes | Pair with Null/Empty Trigger listener for scheduled routes |
| Alternative | Use Static File processor for custom template content |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Blank XML Into Data | `com/pilotfish/eip/modules/other/BlankXMLIntoDataProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Blank XML Into Data Processor -- 26R1.11 -- August 2026.*
