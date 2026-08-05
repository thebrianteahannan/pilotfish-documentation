---
title: "PilotFish Java Objects (Input) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **deserializes Java objects** from the transaction data stream and converts them into an XML representation wrapped in a `<DataStream>` root element. It reads a standard Java `ObjectInputStream` and uses an internal `XMLConverter` to produce the XML.

![At a glance (plain English)](../../_shared/overview-images/overview-java-objects-input.png){ width=95% }

- **Reads** serialized Java objects from the data stream.
- **Converts** each object to XML via `XMLConverter.toXML()`.
- **Wraps** all objects under a `<DataStream>` root element.
- **Replaces** the data stream with the resulting XML.

\newpage

# Purpose

Deep dive into **Java Objects (Input)** (`JavaObjectInputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.JavaObjectInputProcessor` |
| Type string | `Java Objects (Input)` |
| Help ID | `console.processor.java_objects_input` |
| Categories | `FORMAT_CONVERSION`, `XML` |

---

# 1. High-level behavior (`processData`)

1. Create `DocumentBuilderFactory` -> `DocumentBuilder` -> new `Document`.
2. Create root `<DataStream>` element.
3. Wrap `data.getDataStream()` in `ObjectInputStream`.
4. Create `XMLConverter(rootElement)`.
5. Loop: `readObject()` -> `converter.toXML(obj)` until `EOFException`.
6. `XMLUtil.getInputStream(element)` -> `data.setDataStream(result)`.
7. Close input stream in finally block.

---

# 2. Configuration reference

This processor has **no module-specific options**.

## 2.1 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Java serialization security** -- `ObjectInputStream.readObject()` deserializes arbitrary classes; ensure trusted input.
2. **EOFException as control flow** -- the loop terminates on `EOFException`, which is logged at error level.
3. **XMLConverter internals** -- the XML shape depends on the `XMLConverter` implementation (reflection-based).
4. **Pairs with Java Objects (Output)** -- round-trip requires matching `<DataStream>` XML structure.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Legacy integration | Use when receiving serialized Java objects from older systems |
| Security | Restrict to trusted internal networks; consider allowlisting classes |
| Round-trip | Pair with Java Objects (Output) for XML-to-serialized conversion |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Java Objects (Input) processor | `com/pilotfish/eip/modules/other/JavaObjectInputProcessor.java` |
| XMLConverter | `com/pilotfish/eip/modules/other/XMLConverter.java` |

*Deep-dive -- Java Objects (Input) Processor -- 26R1.11 -- August 2026.*
