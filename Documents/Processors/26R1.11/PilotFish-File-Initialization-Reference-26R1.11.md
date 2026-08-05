---
title: "PilotFish File Initialization Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **creates a file from the transaction data** if it does not already exist, then **replaces the transaction stream** with a specified transaction attribute value. Used to initialize output files for appending workflows.

![At a glance (plain English)](../../_shared/overview-images/overview-file-initialization.png){ width=95% }

- **Creates** target directory if it does not exist.
- **Creates** the file and writes transaction data **only if the file does not exist**.
- **Replaces** the transaction stream with a named transaction attribute value.
- **Synchronized** -- thread-safe to prevent race conditions on file creation.

\newpage

# Purpose

Deep dive into **File Initialization Processor** (`FileAppendingInitializationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.FileAppendingInitializationProcessor` |
| Type string | `File Initialization Processor` |
| Categories | `FILES, ATTRIBUTES` |

---

# 1. Conceptual model

```text
Transaction Data + Attribute
        |
        v
  File Initialization Processor (synchronized)
        |
        +-- file missing -> create + write transaction data
        +-- file exists  -> skip creation
        |
        +-- stream = attribute value (InputStream/String/byte[])
        |
        v
  Route continues with attribute as stream
```

---

# 2. High-level behavior (`processData`)

1. Acquire **synchronized lock** on this processor instance.
2. Resolve **Target Directory**; create with `mkdirs()` if absent.
3. Resolve **File Name**; create `File` in target directory.
4. If file does not exist: create it, copy transaction data stream to file via `FileOutputStream`.
5. Read **Attribute Name**; get attribute value from transaction.
6. Set data stream based on attribute type:
   - `InputStream` -> use directly
   - `String` -> wrap in `StringInputStream`
   - `byte[]` -> wrap in `ByteArrayInputStream`
   - Other -> convert via `toString()` and wrap
7. Return `data`.

---

# 3. Configuration reference


## Target Directory

| Property | Value |
|----------|-------|
| **UI label** | Target Directory |
| **Tag** | `TargetDirectory` |
| **Type** | Path |
| **Default** | empty |
| **Required** | no |

Directory for the output file. Created if absent.

## File Name

| Property | Value |
|----------|-------|
| **UI label** | File Name |
| **Tag** | `FileName` |
| **Type** | String |
| **Default** | empty |
| **Required** | no |

Name of the file to create and initialize.

## Attribute Name

| Property | Value |
|----------|-------|
| **UI label** | Attribute Name |
| **Tag** | `TransactionAttribute` |
| **Type** | String |
| **Default** | empty |
| **Required** | no |

Transaction attribute whose value replaces the data stream.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

Reads the user-specified attribute; does not write any attributes.

---

# 5. Known quirks and caveats

**Synchronized on instance** -- prevents concurrent file creation but serializes all transactions through this processor.

**Write-once semantics** -- file only written on first creation; subsequent calls skip the write.

**Attribute type handling** -- supports InputStream, String, byte[], and generic Object via toString().

**No append logic here** -- despite the class name, appending is handled elsewhere; this initializes.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Batch initialization | Use to create header/template files before appending data rows |
| Thread safety | Synchronization ensures only one thread creates the initial file |
| Attribute source | Ensure the named attribute is populated before this processor runs |


---

# 7. Source index

| Topic | Path |
|-------|------|
| File Initialization Processor | `com/pilotfish/eip/modules/file/FileAppendingInitializationProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |

*Deep-dive -- File Initialization Processor Processor -- 26R1.11 -- August 2026.*
