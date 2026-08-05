---
title: "PilotFish Hadoop HDFS Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **writer into a Hadoop HDFS filesystem**. When the route finishes, the payload is written as a file under a directory on the NameNode you point at -- creating the directory if needed, and either overwriting or creating a timestamp-unique name.

![At a glance (plain English)](../../_shared/overview-images/overview-hadoop-hdfs-transport.png){ width=95% }

- **Connects** to Hadoop via Host + Port (`fs.default.name`).
- **Creates** target directory with `mkdirs` when missing.
- **Writes** all transaction bytes to an HDFS path.
- **Create New** appends `_yyyyMMdd_HHmmssSSS` before the extension.

\newpage

# Purpose

Deep dive into the **Hadoop HDFS** transport: URI construction, conflict naming, create/overwrite behavior, and Hadoop Configuration setup.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-hadoop-1.1.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.hadoop.HDFSTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../HDFSTransport.java` |
| Transport type string | `Hadoop HDFS` |
| Description | `A transport for writing to the Hadoop HDFS Filesystem` |
| Help ID | `console.transport.hadoop_hdfs` |
| Category | `HADOOP / WEB / SPECIAL_PROTOCOL / FILESYSTEM` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

```text
Host:Port -> Configuration(fs.default.name)
        |
        v
 mkdirs(TargetDirectory) if needed
        |
        v
 Create New & exists? rename with timestamp
 else fs.create(path, overwrite=true)
        |
        v
 write(all bytes)
```


---

# 2. High-level behavior

From `HDFSTransport.executeTransport`:

1. Read Host / Port; set `configuration.set("fs.default.name", host + ":" + port)`.
2. Build file name; append `.` + FileExtension when extension non-empty.
3. Build URIs: `hostPort + targetDir` and `hostPort + targetDir + "/" + fileName`.
4. `FileSystem.get(configuration)`; if dir missing -> `mkdirs`; if path exists but not directory -> EIPException.
5. Read all bytes with `DataUtil.readBytes`.
6. `getOutputStream`:
   - If file exists and Create New -> `createUniqueFilePath` then `fs.create(newPath)`.
   - Else `fs.create(filePath, true)` (overwrite flag true).
7. Write bytes; IOException -> EIPException.


---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Host | `Host` | String | `""` | Connection | Yes | Used in `fs.default.name` as `host:port` -- often needs `hdfs://nn` scheme in Host |
| Port | `Port` | String | `9000` | Connection | Yes | Concatenated after Host |
| Target directory | `TargetDirectory` | String | `""` | Filesystem | Yes | Path from FS root; prefixed to Host:Port for URI |
| Target file name | `FileName` | String | `""` | Filesystem | Yes | Base name |
| Target file extension | `FileExtension` | String | `""` | Filesystem | No | Optional `.ext` |
| If file exists | `AppendToFile` | Choice | `Create New` | Filesystem | Yes | `Create New`, `Overwrite` only (no Append despite tag name) |



## Inherited AbstractTransport lifecycle

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On any exception: `setTransactionStateError()` then wrap as `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` defaults to `false`. Redis (EvalXML) overrides `sendData` and does not re-wrap through the AbstractTransport path in the same way (see Redis section).


---

# 4. Runtime algorithms

### Unique path

ThreadLocal `SimpleDateFormat("_yyyyMMdd_HHmmssSSS")` -- note leading underscore is **inside** the formatted stamp, so names look like `file_20260804_193055123.xml`.

Rebuild: `fullPath + "/" + baseName + stamp + "." + ext`.

### Overwrite

Always `fs.create(path, true)` when not taking the Create New branch -- truncates/replaces.

### Host URI quirk

Code does `URI.create(hostPortString + targetDir)` where `hostPortString` is `Host:Port`. Successful connections typically require Host to include the HDFS URI scheme/authority expected by the cluster.


---

# 5. Transaction attributes

No registered PilotFish attributes. Target path is not mirrored to `com.pilotfish.TargetFile`.


---

# 6. Worked example

Host `hdfs://namenode`, Port `8020`, Target directory `/data/out`, File name `claims`, Extension `xml`, Create New:

Writes `/data/out/claims.xml`, or `/data/out/claims_20260804_193055001.xml` if present.


---

# 7. Known quirks and caveats

1. **Tag name AppendToFile** but choices are Create New / Overwrite only -- no append stream.
2. **Legacy config key** `fs.default.name` (deprecated in newer Hadoop; still set here).
3. **Tooltip** on FileName mentions "Append to existing file" incorrectly.
4. **Full buffer** of payload in memory before write.
5. Extension-less Create New may produce `name_stamp.` with trailing dot from `"." + ext`.


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Unique drops | Create New (millisecond stamp) |
| Fixed sink file | Overwrite |
| Cluster auth | Ensure JVM/Hadoop site XML / Kerberos outside this module |
| Directory safety | Confirm Target directory is a directory before go-live |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| HDFS transport | `com/pilotfish/eip/modules/hadoop/HDFSTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-hadoop-1.1.3.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-hadoop-1.1.3.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Hadoop-HDFS-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Hadoop HDFS Transport -- 26R1.11 -- August 2026.*
