---
title: "PilotFish Java Objects (Output) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts XML data back into serialized Java objects**. It expects a `<DataStream>` root element with child elements that the `XMLConverter` maps to Java objects via reflection, then writes them to a Java `ObjectOutputStream`.

![At a glance (plain English)](../../_shared/overview-images/overview-java-objects-output.png){ width=95% }

- **Parses** XML with a `<DataStream>` root element.
- **Converts** each child element to a Java object via `XMLConverter.fromXML()`.
- **Serializes** all objects to a binary `ObjectOutputStream`.
- **Replaces** the data stream with the serialized bytes.

\newpage

# Purpose

Deep dive into **Java Objects (Output)** (`JavaObjectOutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.JavaObjectOutputProcessor` |
| Type string | `Java Objects (Output)` |
| Help ID | `console.processor.java_objects_output` |
| Categories | `FORMAT_CONVERSION`, `XML` |

---

# 1. High-level behavior (`processData`)

1. Get EIP cache; wrap in `ObjectOutputStream`.
2. Parse XML document from `data.getDataStream()`.
3. Validate root tag is `"DataStream"`; throw if not.
4. Create `XMLConverter` with `ThrowPropertyNotFoundException` flag.
5. Iterate child elements: `converter.fromXML(element)` -> collect objects.
6. Write all objects to `ObjectOutputStream`, flush and close.
7. `data.setDataStream(cache.getInputStream())`.

---

# 2. Configuration reference

## 2.1 Throw an Exception when property not found

| Property | Value |
|----------|-------|
| **Tag** | `ThrowPropertyNotFoundException` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | Specifies whether transactions should fail when properties aren't found |

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Root must be `<DataStream>`** -- any other root tag throws `EIPException`.
2. **Reflection-based** -- `XMLConverter.fromXML` uses reflection to instantiate classes named in XML.
3. **Property not found** -- when flag is false, missing properties are silently skipped.
4. **Classpath requirement** -- target Java classes must be on the EIP server classpath.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Legacy output | Use when downstream expects Java serialized objects |
| Error detection | Set ThrowPropertyNotFoundException=true during development |
| Round-trip | Pair with Java Objects (Input) for deserialize-to-XML |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Java Objects (Output) processor | `com/pilotfish/eip/modules/other/JavaObjectOutputProcessor.java` |
| XMLConverter | `com/pilotfish/eip/modules/other/XMLConverter.java` |

*Deep-dive -- Java Objects (Output) Processor -- 26R1.11 -- August 2026.*
