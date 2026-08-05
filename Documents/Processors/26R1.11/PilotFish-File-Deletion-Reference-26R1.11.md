---
title: "PilotFish File Deletion Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **deletes a file or directory** (including all contents) from the file system. Optionally throws an exception if deletion fails.

![At a glance (plain English)](../../_shared/overview-images/overview-file-deletion.png){ width=95% }

- **Deletes** a file or recursively deletes a directory and its contents.
- **Exception on Failure** controls whether deletion failures throw or are silent.
- **Null path** -- if file cannot be resolved and exception mode is on, throws.
- **Transaction stream** passes through unchanged.

\newpage

# Purpose

Deep dive into **File Deletion** (`FileDeletionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.FileDeletionProcessor` |
| Type string | `File Deletion` |
| Categories | `FILES` |

---

# 1. Conceptual model

```text
Configured file/directory path
        |
        v
  File Deletion Processor
        |
        +-- file exists  -> recursivelyDelete()
        +-- file null     -> throw or no-op based on setting
        |
        v
  Route continues (stream unchanged)
```

---

# 2. High-level behavior (`processData`)

1. Read **Exception on Failure** flag.
2. Resolve **File Path** via `manager.getFile()`.
3. If file is not null: call `recursivelyDelete(file, fail)`.
   - If directory: list contents, recursively delete each child, then delete directory.
   - If file: delete directly.
   - On failure: throw `EIPException` if `fail` is true.
4. If file is null and `fail` is true: throw `EIPException`.
5. Return `data` (stream unchanged).

---

# 3. Configuration reference


## File Path

| Property | Value |
|----------|-------|
| **UI label** | File Path |
| **Tag** | `FileName` |
| **Type** | Path |
| **Default** | empty |
| **Required** | yes |

Path to the file or directory to delete.

## Exception on Failure

| Property | Value |
|----------|-------|
| **UI label** | Exception on Failure |
| **Tag** | `ExceptionOnFailure` |
| **Type** | Boolean |
| **Default** | true |
| **Required** | no |

Throw an exception if deletion fails.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Recursive deletion** -- directories deleted depth-first; fails if any child cannot be deleted.

**No atomic operation** -- partial deletion possible if a child file is locked.

**File.delete()** -- returns false on failure rather than throwing; behavior controlled by flag.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Cleanup | Use after file-based processing to remove source files |
| Safety | Enable Exception on Failure in production to catch permission issues |
| Symlinks | Be cautious with symlinked directories; recursive delete follows links |


---

# 7. Source index

| Topic | Path |
|-------|------|
| File Deletion | `com/pilotfish/eip/modules/file/FileDeletionProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |

*Deep-dive -- File Deletion Processor -- 26R1.11 -- August 2026.*
