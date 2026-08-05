---
title: "PilotFish FTP / SFTP Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **remote outbox**. When a transaction finishes local processing, this transport uploads the message body as a file on an FTP, FTPS, or SFTP server — choosing the path, conflict behavior, and protocol stack.

![At a glance (plain English)](../../_shared/overview-images/overview-ftp-sftp-transport.png){ width=95% }

- **Uploads** transaction bytes to a remote directory or full path.
- **Supports** regular FTP, explicit/implicit FTPS, and two SFTP stacks (SSHTools / JSCH).
- **Handles** name conflicts via unique suffix unless overwrite/append is set.
- **Optionally** keeps connections, retries, verifies remote presence, and times out the whole put.

\newpage

# Purpose

This document is a **deep dive** into the **FTP / SFTP** transport as shipped in **`eip.war.hs.26R1.11`**: protocol selection, path resolution, put/append, keep-alive handlers, timeouts, and FTPS certificate options.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-ftp-1.1.2.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.file.ftp.FTPTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../FTPTransport.java` |
| Transport type string | `FTP / SFTP` |
| Description | `Stores data as files in a specified directory on a remote FTP server.` |
| Help ID | `console.transport.ftp` |
| Categories | `FILESYSTEM`, `FTP`, `WEB`, `SPECIAL_PROTOCOL` |

**Related classes:**

| Class | Role |
|-------|------|
| `FTPTransport` | Timeout FutureTask wrapper, keep-connection handler map |
| `FtpTransportHandler` / factory | Protocol-specific handlers |
| `FtpFtpsTransportHandler` | Commons-Net FTP/FTPS store/append |
| `SftpTransportHandler` | SSHTools SFTP put + optional Set File Timestamp |
| `SFTPJschTransportHandler` | JSCH SFTP put + Write From Home |
| `FtpTransportCommons` | Path build, unique-name collision logic |
| `FtpCommons` | Credentials, FTPS keystore/truststore, progress monitors |

> Derived from WAR bytecode (CFR). Narrative follows `executeTransport` / handler puts.

---

# 1. Conceptual model

```text
FTPTransport.executeTransport (synchronized on module)
      |
      v
 getTransportHandler(keepConnection?)
      |
      v
 FutureTask on "FTP Transport Runner Thread"
      |   optional Timeout seconds
      v
 handler.connect if needed
 handler.executeTransport
      |
      +-- resolve remote path (full path OR dir+name+ext)
      +-- store / append / SFTP put modes
      +-- optional Check for File
      |
      finally: close unless Keep Connection
```

UI descriptor title remains legacy `"FTPTransportOld"`.

---

# 2. High-level behavior

1. Read **Connection Timeout** (`Timeout`, seconds). `0` disables FutureTask time cap.
2. Resolve handler for **FTP Type** (new each call, or reuse from `liveHandlers` when **Keep Connection**).
3. Synchronize on transport instance; start NTM thread running `execute(handler, data)`.
4. `ftpFuture.get(timeout)` or unbounded `get()`.
5. Interrupted/Timeout -> cancel future, force `keepConnection=false`, throw `EIPException("FTP connection timeout / deadlock encountered")`.
6. ExecutionException -> `EIPException("Unable to execute FTP transport")`.
7. `finally`: close handler unless keep-connection still true.
8. Inner `execute`: synchronized on handler; connect if needed; interrupt checks; `handler.executeTransport(data)`.
9. `systemShutdown`: close all live connected handlers.

### Path resolution (`FtpTransportCommons.getNameFromTargetPath`)

1. **Specify full file path = Enabled** -> use `FullPathToFile` as remote target string.
2. Else build `FileName` + optional `.` + `FileExtension`.
3. If **neither** Overwrite nor Append:
   - List matching remotes via handler `getMatchingFiles`.
   - If matches exist, pick unique name `base-N.ext` via `appendIndexToFilename`.
4. Else / if no unique candidate: `ensureEndingSeparator(TargetDirectory) + fileName` (cwd/`./`/`/.` treated as no directory prefix when generating uniqueness list path).

Append on SFTP stacks often uses `generateFullNameFromConfig` (no uniqueness rename) then resume/append-style put flags.

---

# 3. Configuration reference

## 3.1 Basic path & protocol

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| FTP Type | `FTPTransportType` | Choice | `Regular FTP` | Basic | Yes | Five stacks (below) |
| Host | `Host` | String | `""` | Basic | Yes | Required |
| Port | `Port` | Integer | `21` | Basic | Yes | 21 FTP/FTPS; 22 typical SFTP |
| Target directory | `TargetDirectory` | String | `""` | Basic | Yes* | Some servers require trailing `/`; `.` / `./` = cwd; `/` = root |
| Target file name | `FileName` | String | `""` | Basic | Yes* | Base name |
| Target file extension | `FileExtension` | String | `""` | Basic | No | Dot prepended when non-empty |
| Specify full file path | `UseFullFilePath` | Choice | `Disabled` | Basic | No | `Enabled` / `Disabled` |
| Path to file | `FullPathToFile` | String | `""` | Basic | Yes* | When full path enabled |

**FTP Type choices:** Regular FTP; FTP over SSL (Explicit); FTP over SSL (Implicit); Encrypted FTP (SSH/SFTP); Encrypted FTP (JSCH SSH/SFTP).

### Dependency panels

- `UseFullFilePath=Disabled` -> directory, name, extension.
- `UseFullFilePath=Enabled` -> full path only.

## 3.2 Advanced

| UI label | Tag | Type | Default | Tab | Nuances |
|----------|-----|------|---------|-----|---------|
| Connection Timeout | `Timeout` | Time (sec) | `300` | Advanced | Entire FutureTask; `0` disables |
| Socket Timeout | `Sftp_SocketTimeout` | Time (sec) | `0` | Advanced | Connect wait; SFTP `<=0` -> library default ~30s |
| Retry Connection | `RetryConnection` | Boolean | `false` | Advanced | Second connect attempt after delay |
| Retry Delay | `RetryDelay` | Time | `1` | Advanced | Visible when retry true; `-1` = no delay |
| Keep Connection | `KeepConnection` | Boolean | `false` | Advanced | Handler cached by factory key; closed on shutdown/timeout |
| Passive Mode | `UsePassiveMode` | Boolean | `true` | Advanced | FTP/FTPS types only |
| SSL Protocol | `SSLProtocol` | Choice | `TLS` | Advanced | FTPS; choices SSLv2/SSLv3/TLS |
| Data Channel Protection Level | `Protection` | Choice | `Private (P)` | Advanced | FTPS PROT: P/C/S/E/Not Specified |
| File Type | `FileType` | Choice | `Binary` | Advanced | Binary vs Text (ASCII) on FTP/FTPS |
| Append to File | `AppendToFile` | Boolean | `false` | Advanced | Append/resume style put |
| Overwrite existing | `Overwrite` | Boolean | `false` | Advanced | Shown when Append=false; skips unique rename when true |
| Check for File | `CheckForFileAfterWriting` | Boolean | `false` | Advanced | Post-put remote list validation |
| Fail on FALSE return result | `FAIL_ON_FALSE_RESULT` | Boolean | `true` | Advanced | FTP/FTPS: treat `storeFile`/`appendFile` false as error |
| JSCH Write From Home | `WriteFromHome` | Boolean | `false` | Advanced | JSCH only: `cd` home before put |
| Set File Timestamp | `SetFileTime` | Boolean | `true` | Advanced | SSHTools SFTP: set atime/mtime after put |

Note: constant `EnsureSlash` exists on `FTPTransport` but is **not** registered in the configuration descriptor (unused UI option in this WAR).

## 3.3 Credentials (`FtpCommons.getCredentialsDescriptor`)

| UI label | Tag | Type | Default | Tab | Nuances |
|----------|-----|------|---------|-----|---------|
| User name | `UserName` | String | `""` | Credentials | Required |
| Password | `Password` | Password | `""` | Credentials | Optional with key auth |
| Use key file | `KeyAuthentication` | Boolean | `false` | Credentials | SFTP types only (dependency) |
| Select key file | `KeyFileName` | Path | `""` | Credentials | When key auth; falls back to `sftp_key.dat` |

Key auth + path items depend on FTP Type = SSH/SFTP or JSCH SSH/SFTP.

## 3.4 Certificates (FTPS)

| UI label | Tag | Type | Default | Tab | Nuances |
|----------|-----|------|---------|-----|---------|
| Use Key Store | `UseKeyStore` | Boolean | `false` | Certificates | Client certs (2-way SSL) |
| Key Store | `KeyStoreFilePath` | File | `""` | Certificates | Required when use key store |
| Key Store Type | `KeyStoreFileType` | String | `""` | Certificates | Recommend JKS |
| Key Store Password | `KeyStoreFilePassword` | Password | `""` | Certificates | |
| Use Trust Store | `UseTrustStore` | Boolean | `false` | Certificates | Validate server cert |
| Trust Store | `TrustStoreFilePath` | File | `""` | Certificates | |
| Trust Store Type | `TrustStoreFileType` | String | `""` | Certificates | |
| Trust Store Password | `TrustStoreFilePassword` | Password | `""` | Certificates | |

`readConfiguration` auto-sets `UseKeyStore`/`UseTrustStore` to true when legacy path/type values exist without the boolean flags.

## 3.5 Inherited AbstractTransport

| Behavior | Detail |
|----------|--------|
| Lifecycle | `sendData` -> `checkRequiredData` -> `executeTransport` -> complete/error |
| Batch sync | `false` |
| Parent routing | Available via `AbstractTransport` parent accessors |

---

# 4. Protocol-specific put algorithms

### FTP / FTPS (`FtpFtpsTransportHandler`)

- Non-append: `storeFile(target, stream)`.
- Append: `appendFile(target, stream)`.
- If `!outputStreamed && FAIL_ON_FALSE_RESULT` -> EIPException with reply code.
- Requires positive intermediate/completion reply handling (`completePendingCommand` when intermediate).
- Optional `CheckForFileAfterWriting` lists remote; missing file -> IOException; ambiguous names -> warn logs.

### SFTP SSHTools (`SftpTransportHandler`)

- Non-append: `sftpClient.put(is, targetName)`.
- Append: `generateFullNameFromConfig`; if remote exists put with resume flag `1L`, else normal put.
- Optional `SetFileTime` updates last access/modified via subsystem attributes (errors logged, not always fatal).
- Check-for-file throws EIPException on name mismatch (stricter than FTP warn path).
- Certain `SSHServerAPI.SFTP.fxp_attrs` errors logged as warn and swallowed (legacy quirk).

### SFTP JSCH (`SFTPJschTransportHandler`)

- Optional `WriteFromHome` -> `sftpChannel.cd(home)` before put.
- Non-append put with progress monitor; append uses put mode `2`.
- Check-for-file via `ls` + `SFTPJschUtils` entry helpers.

---

# 5. Transaction attributes

## 5.1 Written by this transport

None specifically in the handler put path (unlike Directory File’s `TargetFile*` attributes).

## 5.2 Consumed

Configuration values only (plus any OGNL/enhanced substitutions the manager applies). Credentials/key material resolved through `ResourceLoader`.

---

# 6. Worked example — SFTP unique name drop

- FTP Type: Encrypted FTP (SSH/SFTP)
- Host `files.partner.com`, Port `22`
- Target directory `/inbound/claims/`
- File name `claim`, extension `xml`
- Append false, Overwrite false
- Keep Connection false, Timeout `300`
- Check for File true

Behavior:

1. Handler connects SFTP.
2. If `claim.xml` exists remotely, uploads as `claim-1.xml` (or next free index).
3. Lists remote to verify presence; mismatch fails the transaction.
4. Connection closed after put.

---

# 7. Known quirks and caveats

1. **Instance + handler synchronization** — concurrent puts on one module instance serialize; keep-connection keys share handlers carefully.
2. **Timeout cancels keep-alive** for that failure path (`keepConnection=false` in catch).
3. **Unique rename only when both Append and Overwrite are false**.
4. **SFTP append path skips uniqueness** (`generateFullNameFromConfig`).
5. **FAIL_ON_FALSE_RESULT** — some FTP servers return false despite success; uncheck to ignore.
6. **Trailing slash** — still server-dependent despite ensureEndingSeparator helpers.
7. **EnsureSlash tag unused** in UI for this WAR.
8. **Descriptor title** `FTPTransportOld` is cosmetic leftover.
9. **Set File Timestamp** meaningfully applied on SSHTools SFTP handler; not the same on JSCH put path in decompile.
10. **Stream consumed** by remote put; no local TargetFile attribute published.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Prefer modern SFTP | Use SSHTools or JSCH with key auth; disable unused FTPS cert tabs |
| Flaky networks | Enable Retry Connection; tune Socket Timeout; keep Connection Timeout above worst put |
| Exactly-once names | Overwrite false + Append false for numeric suffix uniqueness |
| Partner requires home-relative JSCH | Enable JSCH Write From Home |
| False FTP completions | Start with Fail on FALSE = true; disable only after confirming server quirk |
| High volume | Keep Connection true for same host/user; monitor stale sessions; rely on systemShutdown cleanup |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| FTP / SFTP transport | `com/pilotfish/eip/modules/file/ftp/FTPTransport.java` |
| Path / uniqueness | `com/pilotfish/eip/modules/file/ftp/FtpTransportCommons.java` |
| FTP/FTPS handler | `com/pilotfish/eip/modules/file/ftp/FtpFtpsTransportHandler.java` |
| SFTP handler | `com/pilotfish/eip/modules/file/ftp/SftpTransportHandler.java` |
| JSCH handler | `com/pilotfish/eip/modules/file/ftp/SFTPJschTransportHandler.java` |
| Credentials / certs | `com/pilotfish/eip/modules/file/ftp/FtpCommons.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-ftp-1.1.2.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-ftp-1.1.2.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-FTP-SFTP-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- FTP / SFTP Transport -- 26R1.11 -- August 2026.*
