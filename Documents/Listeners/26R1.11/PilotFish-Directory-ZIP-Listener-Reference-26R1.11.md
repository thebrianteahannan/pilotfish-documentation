---
title: "PilotFish Directory ZIP Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **packages a folder into a ZIP file** and starts one integration transaction with that ZIP as the payload. It is built for batch drops where each subdirectory (or an entire polling folder) should be processed as a single unit, then removed or archived.

![At a glance (plain English)](../../_shared/overview-images/overview-directory-zip-listener.png){ width=95% }

- **Polls** a directory on a schedule.
- **Selects** either the whole polling folder or the **oldest subdirectory** (by latest file mtime).
- **ZIPs** all files recursively into one transaction stream.
- **Deletes or moves** the source folder after dispatch (not after route success).

\newpage

# Purpose

Deep dive into the **Directory ZIP** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.DirectoryZIPListener` |
| Type string | `Directory ZIP` |
| Description | `Periodically ZIPs up the oldest subdirectory of the specified directory path and processes it as a transaction stream.` |
| Implements | `FileFilter` (accept criteria for subdirs) |

**Contrast with Directory / File listener:** One transaction per **folder batch** as ZIP bytes, not one transaction per file. Post-process operates on the **directory**, not per-file stream close.

---

# 1. High-level behavior

1. **Engage:** `scheduleAtFixedRate(doListening, 1s, PollingInterval seconds)`.
2. **Each poll:**
   - **Full path mode** (`UseFullFilePath` = Enabled): ZIP single file's parent folder context or path target
   - **Directory mode:** `listenOnDirectory` on polling directory
     - **Process only oldest subdir** = true: pick subdirectory with oldest "last modification time" (recursive max mtime)
     - false: ZIP contents of polling directory itself
   - `processFile`: recursively add files to `ZipOutputStream`, dispatch cache stream, return directory `File`
   - **Post-process** entire directory: Delete (`FileUtils.deleteDirectory`), Move (`moveDirectoryToDirectory`), or Keep
3. **Max Transactions Per Run** resets `serializedTxsLeft` but typical ZIP flow processes **one** folder per poll when quota allows.

```text
doListening()
  [UseFullFilePath?] processFile(single path)
  else listenOnDirectory(pollingDir, onlyOldestSubdir)
    -> processFile(chosenDir) -> ZIP + dispatchListeners
  postProcess(processedDir): Delete | Move | Keep
```

---

# 2. Configuration reference

## 2.1 Basic

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling interval | `PollingInterval` | required | Seconds |
| Polling directory | `PollingDirectory` | `""` | Hidden when full path enabled |
| Specify full file path | `UseFullFilePath` | Disabled | Enabled / Disabled |
| Path to file/folder | `FullPathToFile` | `""` | When full path enabled |

## 2.2 Advanced

| Label | Tag | Default |
|-------|-----|---------|
| Process only oldest subdir | `ProcessOldestSubdir` | false |
| Max Transactions Per Run | `SerializedTransactionsTag` | 250 (1–255) |

## 2.3 Post-process

| Label | Tag | Default |
|-------|-----|---------|
| Postprocess operation | `PostProcessOperation` | Delete |
| Target directory | `TargetDirectory` | `""` | Visible for Move |

Choices: `Delete`, `Move`, `Keep`.

## 2.4 Criteria

| Label | Tag | Default |
|-------|-----|---------|
| Min seconds since file modified | `MinSecondsSinceFileModified` | 10 |
| Min days since file modified | `MinDaysSinceFileModified` | -1 (disabled) |
| Max days since file modified | `MaxDaysSinceFileModified` | -1 |

Applied in `accept()` for subdirectory selection and `gpmAccept`.

## 2.5 Scheduling

Inherited `getSchedulerConfigurationDescriptor()`.

**Immediate save:** true. **Descriptor title:** `"DirectoryListener"` (legacy title string in bytecode).

---

# 3. File acceptance (`accept` + `gpmAccept`)

For **Process oldest subdir** mode, subdirectories must pass:

1. All contained files pass min/max **days** since modified (per file in dir)
2. Each file passes `gpmAccept` (writable, min **seconds** since modified)
3. Directory itself passes `gpmAccept`

**gpmAccept:** rejects non-writable files; requires `timeDiff >= MinSecondsSinceFileModified * 1000` (or negative timeDiff allowed).

---

# 4. ZIP and dispatch

- Recursive `processFiles`: zip entry path = relative path with `/` separators
- Transaction stream: ZIP bytes in EIP file cache
- `dispatchListeners` — **async** (not synchronous mode in this class)
- Attributes from `createTransactionAttributes`

---

# 5. Transaction attributes

| Key | Meaning |
|-----|---------|
| `com.pilotfish.FileName` | Directory name |
| `com.pilotfish.FileSize` | `file.length()` on directory File object |
| `com.pilotfish.SourceFile` | Directory `File` |
| `com.pilotfish.PollingCycleSize` | cycle size arg (typically 1) |
| `com.pilotfish.RelativeSourceFolderPath` | Parent path relative to polling root |
| `com.pilotfish.FilesList` | `List<File>` of all files zipped |
| `com.pilotfish.FilesXML` | JAXB XML list of file metadata |

**FilesXML structure:** `FileList` / `Entry` with FileName, FilePath, FileSize, LastModified.

---

# 6. Inherited AbstractListener options

Standard base configuration: trigger-only, CLI, restart on error, FIFO, throttling, inactivity, scheduling (see Directory Listener reference §4).

---

# 7. Worked example

**Polling directory:**

```text
/inbound/
  batchA/file1.txt
  batchB/file2.txt
```

**Settings:** Process oldest subdir = true, Delete post-process, min seconds = 10.

1. Poll computes `calculateLastModificationTime` for each subdir; picks older of batchA vs batchB
2. ZIP contains that subdir's files only
3. One transaction with ZIP payload + FilesList
4. `FileUtils.deleteDirectory` on processed subdir
5. Next poll processes remaining subdir

---

# 8. Known quirks

1. **Post-process after dispatch, not route completion** — failed route does not restore deleted folder.
2. **Read-only files fail acceptance** — `canWrite` required in `gpmAccept`.
3. **Full path mode** throws if file missing; uses parent for relative path attributes.
4. **Move failure** logs error; does not retry with same mechanism as Directory listener AutoDelete stream.
5. **Max Transactions Per Run** mainly gates `serializedTxsLeft` at start; ZIP path usually emits one transaction.
6. **No combine/tokenizer/sync** options present unlike Directory listener.

---

# 9. Operational recommendations

| Goal | Settings |
|------|----------|
| Ordered batch pickup | Process oldest subdir = true |
| Single drop folder | Process oldest subdir = false |
| Safe handoff | Move to archive dir instead of Delete |
| Slow writers | Increase min seconds since modified |

---

# 10. Source index

| Topic | Path |
|-------|------|
| DirectoryZIPListener | `com/pilotfish/eip/modules/file/DirectoryZIPListener.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
