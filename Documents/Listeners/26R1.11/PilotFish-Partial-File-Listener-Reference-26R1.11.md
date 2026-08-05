---
title: "PilotFish Partial File Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Use this when files may still be **growing** on disk. Each poll reads only the bytes reported by `File.length()` at that moment, sends them as a transaction, and **leaves the file in place** — so the next poll can pick up newly appended data.

![At a glance (plain English)](../../_shared/overview-images/overview-partial-file-listener.png){ width=95% }

- **Polls** a directory (optionally recursive) on a schedule.
- **Matches** file names with a regular expression (default `.*`).
- **Reads** up to current file length — no delete, move, or truncate.
- **Emits** one transaction per matched file per poll cycle.

\newpage

# Purpose

Deep dive into the **Partial File Listener** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.PartialFileListener` |
| Type string | `Partial File Listener` |
| Description | `Reads file contents up to file system reported length and creates transactions from them; files are not "processed" thereafter` |

**Contrast with Directory / File listener:** No post-process; no min-seconds-since-modified guard; snapshot semantics for append-only or in-progress files.

---

# 1. High-level behavior

1. **Engage:** scheduled `doListening` every **Polling Interval** seconds (initial delay 1s).
2. **Each poll:**
   - Resolve polling directory (string path — `new File(manager string)`, not `getFile` loader)
   - Walk directory (recursive if enabled)
   - For each file: name regex match + optional min/max **days** since modified + `canRead`
   - Increment `pollingCycleID` if any files accepted
   - For each accepted file: read `file.length()` bytes into default cache, `dispatchListeners`
3. **No** delete, move, or mark-processed — same file matches every poll until removed externally.

```text
doListening()
  checkDirectory / checkFile -> acceptedFiles list
  if acceptedFiles not empty: pollingCycleID++
  for each file: sendFile()
    read min(length, remaining) bytes to cache
    dispatchListeners
```

---

# 2. Configuration reference

| Label | Tag | Default | Tab | Required |
|-------|-----|---------|-----|----------|
| Polling Directory | `PollingDirectory` | `""` | Basic | Yes |
| Poll Recursively | `Recursive` | false | Basic | No |
| Polling Interval | `PollingInterval` | required | Basic | Yes |
| File Name Pattern | `FileNamePattern` | `.*` | Basic | Yes |
| Min Days Since Modified | `MinimumModifiedAge` | -1 | Criteria | No |
| Max Days Since Modified | `MaximumModifiedAge` | -1 | Criteria | No |

**Name pattern:** `Pattern.compile` + `matcher(file.getName()).matches()` — full name match, not path.

**Age filters:** `-1` disables min or max day check. Days = `(now - lastModified) / 86400000`.

**Immediate save:** true.

---

# 3. Read algorithm (`sendFile`)

1. Open `FileInputStream`
2. Loop: read up to 1024-byte buffer chunks until `totalRead == file.length()` at poll start
3. Copy to **default** EIP cache (not file cache)
4. Close streams, dispatch

**Important:** Length is fixed at start of `sendFile`. If the file grows during read, extra bytes are **not** included until a later poll. If the file shrinks, read may behave according to stream EOF.

---

# 4. Transaction attributes

| Key | Value |
|-----|-------|
| `com.pilotfish.SourceFile` | Source `File` |
| `com.pilotfish.FileName` | Base name without extension |
| `com.pilotfish.FileExtension` | After last `.` |
| `com.pilotfish.FileBytesRead` | Bytes read this poll (**not** registered in `registerAttributes` but set at runtime) |
| `com.pilotfish.PollingCycleID` | Incremented per poll with ≥1 file |
| `com.pilotfish.PollingCycleSize` | Count of files in this poll batch |

Registered metadata omits `FileBytesRead` and `FileSize` (unlike Directory listener).

---

# 5. Inherited AbstractListener options

Standard Advanced / Throttling / Inactivity / Scheduling from `AbstractListener` (see Directory Listener reference).

---

# 6. Worked example

**Scenario:** Application appends to `events.log` continuously.

**Config:** Polling interval 30s, pattern `events\.log`, not recursive.

| Poll | File length | Transaction payload |
|------|-------------|-------------------|
| 1 | 1000 bytes | first 1000 bytes |
| 2 | 2500 bytes | **full 2500 bytes** (not delta-only) |

The listener always reads from offset 0 through current length — **not** incremental tail tracking. Downstream must deduplicate or use other patterns for true append-only delta pickup.

---

# 7. Known quirks

1. **Full file reread each poll** — not tail/offset tracking; growing files re-send earlier bytes every poll.
2. **No post-process** — files never removed by listener.
3. **No min-seconds stability check** — unlike Directory listener GPM guard.
4. **Polling directory** via raw string path — may differ from `ConfigurationManager.getFile` resolution on other listeners.
5. **Single directory listing** — if polling path is a file, `checkDirectory` treats it as file via else branch in logic (directory branch skipped when not directory — actually code goes to else `checkFile(directory,...)` when not directory).
6. **FileBytesRead** runtime attribute not in registered metadata catalog.

---

# 8. Operational recommendations

| Goal | Approach |
|------|----------|
| True tail follow | Prefer Directory listener + custom processor, or external rotation |
| Snapshot for QA | Short interval + move/archive file externally after route handles |
| Filter drops | Tighten File Name Pattern regex |
| Stale files | Use min/max days since modified |

---

# 9. Source index

| Topic | Path |
|-------|------|
| PartialFileListener | `com/pilotfish/eip/modules/file/PartialFileListener.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
