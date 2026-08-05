---
title: "PilotFish File Operation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **performs filesystem operations** -- delete, move, rename, copy, or create files and folders -- without changing the transaction data stream. It is the route's general-purpose file-management utility.

![At a glance (plain English)](../../_shared/overview-images/overview-file-operation.png){ width=95% }

- **Deletes** a file or folder recursively.
- **Moves** or **copies** a file/folder to a target directory (with optional overwrite).
- **Renames** a file or folder to a new path.
- **Creates** an empty file or an empty folder.
- Optionally swallows errors via the "Exception on Failure" toggle.

\newpage

# Purpose

Deep dive into **File Operation** (`FileOperationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.file.FileOperationProcessor` |
| Type string | `File Operation` |
| Help ID | `console.processor.file_operation` |
| Categories | `FILES` |

---

# 1. Conceptual model

```text
Configured path (FileName)   +   Operation choice
        |                              |
        v                              v
  File Operation Processor
        |
        +-- Delete   -> recursivelyDelete(file)
        +-- Move     -> copyToDir + recursivelyDelete source
        +-- Copy     -> copyToDir (overwrite optional)
        +-- Rename   -> file.renameTo(target)
        +-- Create File   -> createEmptyFile (overwrite optional)
        +-- Create Folder -> createEmptyFolder (overwrite optional)
        |
        v
  Route continues -- data stream unchanged
```

---

# 2. High-level behavior (`processData`)

1. Resolve **TargetDirectory** (used by Move/Copy/Rename).
2. Read **PostProcessOperation** string.
3. Read **Overwrite** boolean.
4. For **Move** / **Copy**: validate target is a directory; throw `EIPException` if not.
5. Resolve **FileName** path via `manager.getFile(...)`.
6. If file is null -> throw `EIPException` ("could not find file").
7. Dispatch by operation:
   - **Move/Copy file**: `FileUtils.copyFileToDirectory` (with overwrite flag); Move then deletes source.
   - **Move/Copy directory**: `FileUtils.copyDirectoryToDirectory`; Move then deletes source.
   - **Delete**: `FileUtils.recursivelyDelete`.
   - **Create Folder**: `FileUtils.createEmptyFolder` (overwrite flag).
   - **Create File**: `FileUtils.createEmptyFile` (overwrite flag).
   - **Rename**: if target is a directory, appends original filename; calls `file.renameTo`.
8. All exceptions wrapped in `EIPException`.
9. If **Exception on Failure** is `false`, exceptions are caught and swallowed.
10. Return `data` (stream unchanged).

---

# 3. Configuration reference

## 3.1 File or Folder

| Property | Value |
|----------|-------|
| **UI label** | File or Folder |
| **Tag** | `FileName` |
| **Type** | Path |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | Specifies the file whose contents will be used to replace the transaction data |

## 3.2 Operation

| Property | Value |
|----------|-------|
| **UI label** | Operation |
| **Tag** | `PostProcessOperation` |
| **Type** | Multiple choice |
| **Choices** | `Delete`, `Move`, `Rename`, `Copy`, `Create File`, `Create Folder` |
| **Default** | `Delete` |
| **Tooltip** | The operation to be performed once the file is picked up. |

## 3.3 Target File or Directory

| Property | Value |
|----------|-------|
| **UI label** | Target File or Directory |
| **Tag** | `TargetDirectory` |
| **Type** | Path |
| **Visible when** | Operation = Move, Copy, or Rename |
| **Writeability** | checked |
| **Tooltip** | The file or directory to be moved to, renamed to, or copied to. |

## 3.4 Overwrite the existing file

| Property | Value |
|----------|-------|
| **UI label** | Overwrite the existing file |
| **Tag** | `Overwrite` |
| **Type** | Boolean |
| **Default** | `false` |
| **Visible when** | Operation = Move, Copy, Create File, or Create Folder |
| **Tooltip** | If enabled, the existing file will be overwritten. |

## 3.5 Exception on Failure

| Property | Value |
|----------|-------|
| **UI label** | Exception on Failure |
| **Tag** | `ExceptionOnFailure` |
| **Type** | Boolean |
| **Default** | `true` |
| **Tooltip** | If enabled, the operation will throw an exception on failure. |

## 3.6 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

1. **Move is copy-then-delete** -- not an atomic rename; partial failures leave source intact.
2. **Rename to directory** -- if target path is a directory, the processor appends the original filename automatically.
3. **Rename failure** -- uses `File.renameTo()` which silently fails across filesystems; wraps as IOException.
4. **Exception on Failure = false** -- all errors are silently swallowed; monitor logs carefully.
5. **Data stream untouched** -- this processor does not read or modify the transaction body.

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Archive files | Use Move with Overwrite=false to a dated directory |
| Idempotent create | Set Overwrite=true for Create File/Folder |
| Cross-volume move | Prefer Copy + separate Delete over Move/Rename |
| Error visibility | Keep Exception on Failure=true in production |

---

# 7. Source index

| Topic | Path |
|-------|------|
| File Operation processor | `com/pilotfish/eip/modules/file/FileOperationProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |

*Deep-dive -- File Operation Processor -- 26R1.11 -- August 2026.*
