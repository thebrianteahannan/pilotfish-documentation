---
title: "PilotFish EDI 999 Generation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **generates an EDI 999 acknowledgment** XML document from the current EDI XML transaction and SNIP validation results. Trading partner information can come from the inbound data or a database.

![At a glance (plain English)](../../_shared/overview-images/overview-edi-999-generation.png){ width=95% }

- **Transforms** EDI XML + SNIP results into a 999 acknowledgment via built-in XSLT.
- **Trading partner** data sourced from inbound EDI or a JDBC database.
- **Skip rules** -- optional XML file specifying SNIP rule IDs to ignore.
- **Custom XSLT** option to override the built-in 999 transformation.
- **Uses Saxon XSLT 3.1** engine for transformation.

\newpage

# Purpose

Deep dive into **EDI 999 Generation** (`Edi999GenerationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.transform.edi.Edi999GenerationProcessor` |
| Type string | `EDI 999 Generation` |
| Categories | `EDI` |

---

# 1. Conceptual model

```text
EDI XML + SNIP Validation Results
        |
        v
  EDI 999 Generation Processor
        |
        +-- built-in XSLT (with/without DB) or custom XSLT
        +-- Saxon 3.1 engine
        |
        v
  999 Acknowledgment XML -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Build XSLT parameters map: add skip-rule content if **Skip Rule ID File** is set.
2. If **Trading Partner From** = Database: add JDBC params (driver, URL, user, pass).
3. If **Use Custom XSLT** is true: load custom XSLT file, transform via `xsltTransform`.
4. Otherwise: load built-in XSLT (WithDB or WithoutDB variant); transform via `saxonXsltTransform`.
5. Reset the XSLT source stream for reuse.
6. `data.setDataStream(resultStream)`.
7. Return `data`.

---

# 3. Configuration reference


## Trading Partner From

| Property | Value |
|----------|-------|
| **UI label** | Trading Partner From |
| **Tag** | `TP_FromDB` |
| **Type** | Trigger |
| **Default** | Inbound EDI Data |
| **Required** | no |

Source of trading partner info: Database or Inbound EDI Data.

## Skip Rule ID File

| Property | Value |
|----------|-------|
| **UI label** | Skip Rule ID File |
| **Tag** | `SkipSnipRuleFile` |
| **Type** | File |
| **Default** | empty |
| **Required** | no |

XML file listing SNIP rule IDs to ignore in 999 generation.

## Use Custom XSLT

| Property | Value |
|----------|-------|
| **UI label** | Use Custom XSLT |
| **Tag** | `UseCustomXSLT` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

Override built-in 999 XSLT with a custom file.

## Custom XSLT File

| Property | Value |
|----------|-------|
| **UI label** | Custom XSLT File |
| **Tag** | `CustomXSLTFile` |
| **Type** | File |
| **Default** | empty |
| **Required** | yes |

Path to custom XSLT file. Visible when Use Custom XSLT is true.

## User name

| Property | Value |
|----------|-------|
| **UI label** | User name |
| **Tag** | `UserName` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

DB username (Connection tab). Visible when TP from DB.

## Password

| Property | Value |
|----------|-------|
| **UI label** | Password |
| **Tag** | `Password` |
| **Type** | Password |
| **Default** | empty |
| **Required** | no |

DB password (Connection tab). Visible when TP from DB.

## JDBC driver

| Property | Value |
|----------|-------|
| **UI label** | JDBC driver |
| **Tag** | `JdbcDriver` |
| **Type** | JDBCDriver |
| **Default** | empty |
| **Required** | yes |

JDBC driver class (Connection tab). Visible when TP from DB.

## JDBC URL

| Property | Value |
|----------|-------|
| **UI label** | JDBC URL |
| **Tag** | `JdbcURL` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

JDBC URL (Connection tab). Visible when TP from DB.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Static XSLT source** -- built-in XSLT loaded once and cached in static fields; stream reset after each use.

**Saxon 3.1 required** -- hardcoded to Saxon engine class.

**View buttons** -- UI provides buttons to view sample files, XSLT, and DB scripts (design-time only).

**DataSource option** -- supports JNDI DataSource as alternative to direct JDBC.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| 5010 workflows | Standard 999 generation for X12 5010 acknowledgments |
| Custom responses | Use Custom XSLT when 999 format deviates from standard |
| Database TP | Requires trading partner DB tables; use View DB Script button for schema |


---

# 7. Source index

| Topic | Path |
|-------|------|
| EDI 999 Generation | `com/pilotfish/eip/modules/transform/edi/Edi999GenerationProcessor.java` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |

*Deep-dive -- EDI 999 Generation Processor -- 26R1.11 -- August 2026.*
