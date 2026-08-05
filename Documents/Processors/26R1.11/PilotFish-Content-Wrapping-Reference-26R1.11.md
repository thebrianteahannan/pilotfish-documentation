---
title: "PilotFish Content Wrapping Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **wraps** the current transaction body inside a new XML root element. If the body is valid XML it becomes a child element; if it is plain text it becomes the text content of the wrapper.

![At a glance (plain English)](../../_shared/overview-images/overview-content-wrapping.png){ width=95% }

- **Creates** a new XML document with a configurable root element name.
- **Parses** the body as XML -- if successful, imports it as a child node with `isXML="true"`.
- **Falls back** to text content with `isXML="false"` when parsing fails.
- **Replaces** the transaction stream with the wrapped XML.

\newpage

# Purpose

Deep dive into **Content Wrapping** (`ContentWrappingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.ContentWrappingProcessor` |
| Type string | `Content Wrapping` |
| Categories | `MISC` |

---

# 1. Conceptual model

```text
Transaction Data (XML or text)
        |
        v
  Content Wrapping Processor
        |
        +-- XML body  -> <RootElement isXML="true"><original/></RootElement>
        +-- text body -> <RootElement isXML="false">plain text</RootElement>
        |
        v
  Wrapped XML stream -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Copy transaction data stream into EIP cache.
2. Create a new empty DOM `Document`.
3. Create root element using configured **Root Element Name**.
4. Attempt to parse cached content as XML.
   - **Success**: import parsed document element as deep child of root; set `isXML="true"`.
   - **Failure**: read cached content as string; set as text content of root; set `isXML="false"`.
5. Serialize the new DOM to a fresh cache via `TransformerFactory`.
6. `data.setDataStream(newCache.getInputStream())`.
7. Return `data`.

---

# 3. Configuration reference


## Root Element Name

| Property | Value |
|----------|-------|
| **UI label** | Root Element Name |
| **Tag** | `ElementName` |
| **Type** | String |
| **Default** | XCSData |
| **Required** | yes |

The tag name for the wrapping root element.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**isXML attribute** -- always set on the root element; downstream XSLT can branch on it.

**Namespace-aware parsing** -- `DocumentBuilderFactory.setNamespaceAware(true)` used.

**Full DOM in memory** -- large payloads consume heap during parse + serialize.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Non-XML wrapping | Body is stored as CDATA-like text content; special chars are escaped by serializer |
| Large payloads | Consider XSLT-based wrapping for streaming approach |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Content Wrapping | `com/pilotfish/eip/modules/other/ContentWrappingProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- Content Wrapping Processor -- 26R1.11 -- August 2026.*
