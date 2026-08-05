---
title: "PilotFish File Record Forking Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

When a single file is too large to process in one transaction, this listener **splits it into batches** (CSV lines, EDI messages, HL7 messages, XML elements, fixed-width records, or ZIP entries). It remembers progress across polls until the file is finished, then optionally deletes or moves it.

![At a glance (plain English)](../../_shared/overview-images/overview-file-record-forking-listener.png){ width=95% }

- **Polls** a directory (or one full path) like the Directory listener.
- **Splits** by file type you select — EDI, CSV, HL7, XML, fixed-width, or ZIP.
- **Resumes** partially read files before starting new ones (optional priority).
- **Post-processes** only after the **last** batch from that file.

\newpage

# Purpose

Deep dive into **File Record Forking** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.forking.FileRecordForkingListener` |
| Type string | `File Record Forking` |
| Description | `Reads records from files in a directory and forks them immediately.` |

**Contrast with Directory listener:** Many transactions per file; in-memory progress map `fileProgress`; post-process after final fork only.

---

# 1. High-level behavior

1. **Engage:** start background **file progress checker** thread (5 min sleep, removes map entries for deleted files) + polling scheduler (default interval **30** s).
2. **Each poll:** reset **Max Transactions Per Run** quota; increment `pollingCycleId`.
3. **File selection:** directory listing with name regex (`FileNameRestriction.matches` on base name) and extension equality; optional hidden files; sort with **Prioritize In Progress** (in-progress paths first, then name order).
4. **Requires** `canRead` **and** `canWrite` on each file.
5. **processFile** dispatches by **File Type** to handler (EDI, HL7, CSV, fixed-width, XML, ZIP).
6. Each batch: `dispatchListeners` + optional **Delay Between Transactions** (`Thread.sleep` — label says milliseconds in tooltip but tag is integer delay used as ms in `sendTransaction`).
7. **Post-process** (Delete/Move/Keep) when file fully consumed (`isLastTransaction` path).

Progress: `fileProgress` map stores fork count / skip position per absolute path for resume next poll.

---

# 2. Configuration reference

## 2.1 Directory / polling (Directory-like)

| Label | Tag | Default |
|-------|-----|---------|
| Polling Interval | `PollingInterval` | 30 |
| Polling Directory | `PollingDirectory` | required |
| File/folder name restriction | `FileNameRestriction` | `""` | Regex on base name |
| File extension restriction | `FileExtensionRestriction` | `""` |
| Specify Full File Path | `UseFullFilePath` | Disabled |
| Path to File | `FullPathToFile` | |
| Prioritize In Progress | `PrioritizeInProgress` | true |
| Include Hidden Files | `IncludeHiddenFiles` | false |

## 2.2 Post-process

| Label | Tag | Default |
|-------|-----|---------|
| Postprocess operation | `PostProcessOperation` | `""` (unconfigured) |
| Move to Directory | `TargetDirectory` | | Move only |

Move renames with timestamp suffix: `basename_yyyy-MM-dd_HH.mm.ss.SSS.ext`.

## 2.3 Forking tab (depends on File Type)

| Label | Tag | Default | Visible for |
|-------|-----|---------|-------------|
| File Type | `FileType` | `""` required | — |
| Max Transactions Per Run | `MaxTxns` | 250 | most types (-1 = unlimited in code) |
| Records Per Transaction | `BatchSize` | 5 | EDI, HL7, CSV, fixed, XML |
| Delay Between Transactions | `TransactionDelay` | 25 | most (milliseconds sleep) |
| File Encoding | `FileEncoding` | UTF-8 | text types |
| First Row Header | `FirstRowHeader` | false | CSV, fixed (non-length) |
| Records Are Length Delimited | `RecordLengthDelimited` | false | fixed-width |
| Record Length | `RecordLength` | 1 | length-delimited fixed |
| Target Element Depth | `TargetDepth` | 1 | XML |
| EDI Segment Separator | `EdiSegmentSeparator` | `~` | EDI |

**File Type choices:** EDI, HL7, CSV, Fixed-Width, XML, Zip (empty unconfigured invalid at runtime).

## 2.4 Scheduling

Inherited scheduler descriptor on configuration.

---

# 3. Forking algorithms by type

## 3.1 CSV / line-delimited (CSV and fixed non-length)

- Optional header row repeated in every batch when **First Row Header**
- Batches of `BatchSize` lines; skip `forkCount * BatchSize` lines on resume
- Sets `com.pilotfish.TextHeader` when header mode

## 3.2 Fixed-width length-delimited

- Skip `forkCount * BatchSize * RecordLength` bytes
- Read fixed char arrays per record

## 3.3 EDI

- Segment scanner with configurable separator (default `~`)
- Batches on ST message counts within ISA/GS envelope
- Appends synthetic GE/IEA (or SE) trailers per batch via `addEndSegementsToContent`
- Resume skips prior fork segments

## 3.4 HL7

- Splits on lines starting with `MSH`
- Batch size = message count per transaction

## 3.5 XML

- SAX `XmlBatchingHandler` at **Target Element Depth**
- On quota exceeded mid-file: `XmlForkingTerminationException` saves fork count to `fileProgress`

## 3.6 ZIP

- One transaction per **non-directory** zip entry (BatchSize not used for entry grouping)
- Extra attributes: `ZipFileName`, `ZipFileExtension`, `ZipFilePath`, `ZipFileFullPath`

---

# 4. Transaction attributes

| Key | Meaning |
|-----|---------|
| `com.pilotfish.FileName` / `FileExtension` / `FileSize` / `SourceFile` | Standard file metadata |
| `com.pilotfish.PollingCycleID` | Poll cycle counter |
| `com.pilotfish.ForkingID` | Batch number within file |
| `com.pilotfish.forking.forkSize` | Configured BatchSize |
| `com.pilotfish.forking.fileType` | File Type setting |
| `com.pilotfish.forking.isLastTransaction` | true on final batch of file |
| Zip / TextHeader keys | When applicable |

---

# 5. Inherited AbstractListener options

Standard base tabs (Advanced, Throttling, Inactivity) from `AbstractListener`.

---

# 6. Worked example

**1000-line CSV**, BatchSize=100, MaxTxns=3, Prioritize In Progress=true.

| Poll | Behavior |
|------|----------|
| 1 | Emits batches 1–3 (300 lines), stores forkCount=3 in fileProgress |
| 2 | Resumes same file (priority), emits batches 4–6 |
| … | Until last batch sets isLastTransaction, then Delete/Move |

New files in folder wait until in-progress file completes unless quota allows interleaving in same poll after quota reset.

---

# 7. Known quirks

1. **Delay label vs units** — configuration item tooltip says milliseconds; value 25 = 25 ms sleep between dispatches.
2. **Name restriction uses regex `matches`** on base name — not substring like Directory listener.
3. **Extension restriction** — single extension string equality, not comma list.
4. **Post-process only on complete file** — partial failure leaves file for retry.
5. **Delete logic** — `if (!file.delete()) throw` (double negation in decompile — failed delete throws).
6. **ZIP type** — one entry per transaction, not grouped by BatchSize.
7. **Progress checker** — 5-minute cleanup only; no flush on disengage beyond map clear.
8. **MaxTxns -1** — treated as `Long.MAX_VALUE` quota.

---

# 8. Operational recommendations

| Goal | Settings |
|------|----------|
| Large EDI files | EDI type + BatchSize on ST count + reasonable MaxTxns |
| CSV with header | First Row Header + BatchSize |
| Fair folder service | Prioritize In Progress = true |
| Rate limit downstream | TransactionDelay + listener throttling |

---

# 9. Source index

| Topic | Path |
|-------|------|
| FileRecordForkingListener | `com/pilotfish/eip/modules/file/forking/FileRecordForkingListener.java` |
| XmlBatchingHandler | `com/pilotfish/eip/modules/file/forking/xml/XmlBatchingHandler.java` |
| EdiSegment | `com/pilotfish/eip/modules/file/forking/edi/EdiSegment.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
