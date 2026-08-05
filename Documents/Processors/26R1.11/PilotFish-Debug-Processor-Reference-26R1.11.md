---
title: "PilotFish Debug Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **dumps the transaction** -- its content, attributes, and environment properties -- to an XML file on disk. The transaction stream is **not modified**; it passes through unchanged after the snapshot is written.

![At a glance (plain English)](../../_shared/overview-images/overview-debug-processor.png){ width=95% }

- **Writes** an XML debug file containing transaction ID, content, attributes, and properties.
- **Auto-creates** the target directory if it does not exist.
- **File name** is `{originatingTxnID}.{txnID}.xml`.
- **Stream preserved** -- data is cached and restored after writing.

\newpage

# Purpose

Deep dive into **Debug Processor** (`DebugProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.DebugProcessor` |
| Type string | `Debug Processor` |
| Categories | `MISC` |

---

# 1. Conceptual model

```text
Transaction Data
        |
        v
  Debug Processor
        |
        +-- cache stream -> write XML to disk
        |     <Debug>
        |       <Content>...</Content>
        |       <Attributes>...</Attributes>
        |       <Properties>...</Properties>
        |     </Debug>
        |
        +-- restore stream from cache
        |
        v
  Route continues unchanged
```

---

# 2. High-level behavior (`processData`)

1. Copy data stream to EIP cache (preserves original for pass-through).
2. Set data stream to cache input stream.
3. Resolve **Target Directory**; create directories if missing (`mkdirs()`).
4. Create file `{originatingTransactionID}.{transactionID}.xml`.
5. Write `<Debug>` XML: originating ID, transaction ID, content (from cache), all attributes, all environment properties.
6. Environment properties gathered from listener context + `EnvironmentConfigReader`.
7. Close writer.
8. Return `data` (stream from cache).

---

# 3. Configuration reference


## Target Directory

| Property | Value |
|----------|-------|
| **UI label** | Target Directory |
| **Tag** | `TargetDirectory` |
| **Type** | String |
| **Default** | empty |
| **Required** | no |

Directory where debug XML files are written. Created if absent.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written; reads all existing attributes for output.

---

# 5. Known quirks and caveats

**UTF-8 reader** -- content read as UTF-8; binary data may produce invalid XML.

**No XML escaping** -- attribute values and content written raw; special chars may break XML well-formedness.

**Property access** -- silently catches errors from listener context access.

**File per transaction** -- high-volume routes produce many files; monitor disk usage.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Development only | Disable or conditionally execute in production to avoid disk/IO overhead |
| Binary data | Content written as-is; XML may be malformed for binary streams |
| Cleanup | Implement scheduled cleanup of debug output directory |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Debug Processor | `com/pilotfish/eip/modules/other/DebugProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- Debug Processor Processor -- 26R1.11 -- August 2026.*
