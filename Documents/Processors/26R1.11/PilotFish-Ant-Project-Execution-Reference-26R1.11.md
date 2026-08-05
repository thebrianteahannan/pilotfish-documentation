---
title: "PilotFish Ant Project Execution Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **executes an Apache Ant build script** -- either from an external file on disk or from the transaction data itself -- and returns the original transaction data unchanged.

![At a glance (plain English)](../../_shared/overview-images/overview-ant-project-execution.png){ width=95% }

- **Runs** an Ant project file (build.xml) against the Apache Ant engine.
- **Supports** external file or inline (transaction data as script).
- **Preserves** the original transaction data after execution.
- **Useful** for file operations, builds, or system tasks within a route.

\newpage

# Purpose

Deep dive into **Ant Project Execution** (`AntProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.file.AntProcessor` |
| Processor type string | `Ant Project Execution` |
| Categories | `MISC` |

---

# 1. High-level behavior (`processData`)

1. Read `UseExternalFile` boolean, `DirectoryPath`, and `Filename` from config.
2. Copy transaction data bytes (preserves original).
3. Create new Ant Project and call `project.init()`.
4. If using external file:
   a. Build File from directory + filename.
   b. Set `ant.file` user property.
   c. Parse the build file with ProjectHelper.
   d. Execute default target.
5. If using inline (transaction data):
   a. Parse transaction bytes via ProjectHelperImpl.
   b. Execute default target.
6. On any exception -> throw EIPException.
7. Return data with original bytes restored as stream.

---

# 2. Configuration reference

## 3.1 Use External File

| Property | Value |
|----------|-------|
| **UI label** | Use External File |
| **Tag** | `UseExternalFile_TAG` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | Specifies whether an external file is executed as an Ant script |

## 3.2 File Directory

| Property | Value |
|----------|-------|
| **UI label** | File Directory |
| **Tag** | `DirectoryPath_TAG` |
| **Type** | Path (directory) |
| **Default** | empty |
| **Tooltip** | Specifies the directory path of the Ant file |

## 3.3 Filename

| Property | Value |
|----------|-------|
| **UI label** | Filename |
| **Tag** | `FileName_TAG` |
| **Type** | String |
| **Default** | empty |
| **Tooltip** | Specifies the name of the Ant file |

## 3.4 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Data preserved** -- transaction bytes are copied before Ant runs; original is restored.
2. **Default target only** -- always executes `project.getDefaultTarget()`.
3. **No output capture** -- Ant stdout/stderr is not captured to transaction.
4. **External file requires both fields** -- both directory and filename must be non-blank.
5. **Security risk** -- executes arbitrary Ant scripts; restrict in production.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| File system tasks | Use for complex file operations (copy trees, zip, etc.) |
| Build automation | Trigger builds from integration routes |
| Security | Restrict which Ant targets and taskdefs are available |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Ant Project Execution | `com/pilotfish/eip/modules/file/AntProcessor.java` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |

---

*Deep-dive documentation -- Ant Project Execution Processor -- 26R1.11 -- August 2026.*
