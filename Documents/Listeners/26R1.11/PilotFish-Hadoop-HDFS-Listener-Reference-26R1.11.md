---
title: "Hadoop HDFS Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **polls a directory on a Hadoop HDFS cluster**, reads matching files into cache, and starts PilotFish transactions. It connects to the NameNode host/port, lists one polling directory (non-recursive), and can delete or move files on HDFS after reading them.

![At a glance (plain English)](../../_shared/overview-images/overview-hadoop-hdfs-listener.png){ width=95% }

- **Polls** HDFS on **Polling interval** (seconds).
- **Filters** by file name substring/regex and extension list.
- **Post-process** Delete, Move (HDFS path), or Keep on cluster.
- **No sub-folder recursion** -- single directory listing only.

\newpage

# Purpose

Deep dive into **Hadoop HDFS** listener: NameNode connection, path filter, read/post-process ordering, and attributes.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-hadoop-1.1.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.hadoop.HDFSListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../HDFSListener.java` |
| Listener type string | `Hadoop HDFS` |
| Description | `A listener to pick up files from the Hadoop HDFS filesystem` |


---

# 1. High-level behavior

1. **Engage:** scheduled `doListening` every **Polling interval**.
2. **Each poll:** `Configuration` with `fs.default.name = Host:Port`; URI = `{fs.default.name}{PollingDirectory}`.
3. **List** directory with `AcceptablePathFilter` (name + extension).
4. **Per file:** open stream, copy to sized cache, **post-process (delete/move)**, then `dispatchListeners`.
5. Missing polling directory -> error notification, no files processed.

```text
doListening()
  fs = FileSystem.get(config)
  listStatus(pollingDir, pathFilter)
  for each file:
    copy to cache
    delete | rename on HDFS
    dispatchListeners
```

---

# 2. Configuration reference

## 2.1 Connection / filesystem

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Host | `Host` | `""` | Connection | NameNode host |
| Port | `Port` | `9000` | Connection | NameNode port |
| Polling interval | `PollingInterval` | `30` | Filesystem | Seconds |
| Polling directory | `PollingDirectory` | `""` | Filesystem | HDFS path from root |
| File name restriction | `FileNameRestriction` | `""` | Filesystem | Substring or regex |
| File extension restriction | `FileExtensionRestriction` | `""` | Filesystem | Comma-separated |

## 2.2 Post-process

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Postprocess operation | `PostProcessOperation` | Delete | Delete / Move / Keep |
| Target directory | `TargetDirectory` | `""` | HDFS move destination |

## 2.3 Inherited base + scheduling

Adds `super.getConfigurationDescriptor()` (base listener options) plus scheduler tabs.

---

# 3. Runtime algorithms

### AcceptablePathFilter

Empty name and extension restrictions -> accept all. Name must contain restriction substring or match regex (`find()`). Extension must be in comma-split list when restrictions present.

### Post-process before dispatch

Unlike FTP/S3 listeners that often post-process after cache, HDFS **deletes or renames before** `dispatchListeners`. Route failure still loses file when Delete/Move selected.

### Move

Creates target directory with `mkdirs` if missing; `rename` to `{TargetDirectory}/{fileName}`.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.SourceFile` | String | Full HDFS path string |
| `com.pilotfish.FileName` | String | Base name |
| `com.pilotfish.FileExtension` | String | Extension |
| `com.pilotfish.FileSize` | Long | File length |
| `com.pilotfish.RelativeSourceFolderPath` | String | Path after fs.default.name prefix |
| `com.pilotfish.hadoop.host` | String | Configured Host |
| `com.pilotfish.hadoop.port` | String | Configured Port |

---

# 5. Worked example

Host `nn1`, Port `9000`, polling dir `/data/inbound`, extensions `csv,txt`:

```text
/data/inbound/a.csv  -> match
/data/inbound/b.log   -> skip (extension)
/data/inbound/sub/x.csv -> not listed (no recursion)
```

With **Postprocess operation** = Move, **Target directory** `/data/archive`, file `a.csv` renamed before route runs.

---

# 6. Known quirks

1. **Post-process before dispatch** -- route errors cannot retry from same file.
2. **No sub-folder scanning** -- only immediate children of polling directory.
3. **No Max Transactions Per Run** quota -- all matches in one listing processed.
4. Uses legacy `fs.default.name` Hadoop configuration key.
5. **Immediate save** enabled.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Reliable handoff | Keep + route copies to permanent store |
| Archive on HDFS | Move + Target directory on same cluster |
| Filter batches | File name / extension restrictions |
| Missing dir detection | Monitor listener errors for directory not found |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| HDFSListener | `com/pilotfish/eip/modules/hadoop/HDFSListener.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*
