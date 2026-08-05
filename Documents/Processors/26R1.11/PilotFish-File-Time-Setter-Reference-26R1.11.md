---
title: "PilotFish File Time Setter Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **sets the last-modified timestamp** of a file on disk to a value you specify (in epoch milliseconds). The transaction data stream is not changed.

![At a glance (plain English)](../../_shared/overview-images/overview-file-time-setter.png){ width=95% }

- **Targets** a file path resolved at runtime.
- **Writes** only the last-modified time (creation and access times are left unchanged).
- **Validates** that the file exists before attempting the update.
- **Throws** if the timestamp is not a valid long or the file is missing.

\newpage

# Purpose

Deep dive into **File Time Setter** (`FileTimeSetterProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.file.FileTimeSetterProcessor` |
| Type string | `File Time Setter` |
| Help ID | `console.processor.FileTimeSetterProcessor` |
| Categories | `FILES` |

---

# 1. Conceptual model

```text
File path + epoch millis
        |
        v
  File Time Setter Processor
        |
        +-- validate path exists
        +-- parse millis as long
        +-- BasicFileAttributeView.setTimes(lastModified, null, null)
        |
        v
  Route continues -- data stream unchanged
```

---

# 2. High-level behavior (`processData`)

1. Resolve **FileTimeSetterPath** via `manager.getStringValue(...)` -> `Paths.get(...)`.
2. If path does not exist -> throw `EIPException("Invalid File Path: ...")`.
3. Obtain `BasicFileAttributeView` for the path.
4. Parse **LastModifiedAttr** as `long`; throw on `NumberFormatException`.
5. Call `setTimes(FileTime.fromMillis(millis), null, null)` -- only last-modified is written.
6. Return `data` unchanged.

---

# 3. Configuration reference

## 3.1 File Path

| Property | Value |
|----------|-------|
| **UI label** | File Path |
| **Tag** | `FileTimeSetterPath` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | The path to the file to set file time attributes on |

## 3.2 Last Modified Time

| Property | Value |
|----------|-------|
| **UI label** | Last Modified Time |
| **Tag** | `LastModifiedAttr` |
| **Type** | String (epoch millis) |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | The last modified time in milliseconds since epoch |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

1. **Epoch millis only** -- no date-string parsing; value must be a valid Java `long`.
2. **Creation and access times unchanged** -- `setTimes` receives `null` for both.
3. **Symlinks followed** -- no `NOFOLLOW_LINKS` option specified.
4. **No directory support notes** -- works on directories too, but behavior is OS-dependent.

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Preserve original timestamp | Capture timestamp before processing, restore after |
| Dynamic timestamp | Use Attribute Population to set the millis value from data |
| Testing | Verify with `ls -la` or equivalent after route completes |

---

# 7. Source index

| Topic | Path |
|-------|------|
| File Time Setter processor | `com/pilotfish/eip/modules/file/FileTimeSetterProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |

*Deep-dive -- File Time Setter Processor -- 26R1.11 -- August 2026.*
