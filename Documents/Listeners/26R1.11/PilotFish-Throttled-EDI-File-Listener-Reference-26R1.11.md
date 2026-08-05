---
title: "PilotFish Throttled EDI File Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This extends **Throttled File** for **X12 EDI**. Each file is split into valid mini-interchanges containing a batch of looping segments (or individual **CLM** claims), each batch running synchronously through the route before the file is archived or deleted.

![At a glance (plain English)](../../_shared/overview-images/overview-throttled-edi-file-listener.png){ width=95% }

- **Inherits** throttled directory polling and concurrent file limits.
- **Splits** by repetition segment (ST, GS, ISA, or custom) with configurable batch size.
- **Special CLM mode** builds one transaction per claim with HL hierarchy renumbering.
- **Appends** SE/GE/IEA trailers so each batch is structurally valid EDI.

\newpage

# Purpose

Deep dive into **Throttled EDI File** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-throttling-1.0.4.jar` |
| Class | `com.pilotfish.eip.modules.file.throttling.EDIThrottledDirectoryListener` |
| Extends | `ThrottledDirectoryListener` |
| Type string | `Throttled EDI File` |

**See also:** [`PilotFish-Throttled-File-Listener-Reference-26R1.11.md`](PilotFish-Throttled-File-Listener-Reference-26R1.11.md) for shared configuration.

---

# 1. High-level behavior

1. Base poll selects EDI files under concurrency rules; file copied to cache.
2. **`processFileStream` override:**
   - Read **EDI Loop Segment** (`RepetitionSegment`) and **EDI Batch Size**
   - If repetition segment = **`CLM`**: claim-aware splitter (`processClaimBatches`)
   - Else: generic segment splitter (`processGenericBatches`)
3. Each batch forked via `spawnTransaction` → synchronous dispatch with timeout
4. `waitForResults` blocks until all batch futures complete
5. Base class completion handler runs for whole file after all batches succeed

Batch attributes:

| Attribute | Meaning |
|-----------|---------|
| `com.pilotfish.BatchNumber` | Batch sequence |
| `com.pilotfish.BatchSize` | Configured EDI batch size (or 1 for CLM) |
| `com.pilotfish.IsLastBatch` | From streamer heuristic |
| `com.pilotfish.BatchLines` | Segment/line count used in trailers |

---

# 2. EDI-specific configuration

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| EDI Batch Size | `BatchSize` | 1 | Repetitions per message (generic mode) |
| Concurrent Transactions | `ConcurrentTransaction` | 1 | Parallel batches per file |
| EDI Loop Segment | `RepetitionSegment` | `""` | Segment ID to count (e.g. ST, GS, ISA, CLM) |

**Concurrent Transactions** must be ≥ 1.

---

# 3. Generic batching algorithm

Uses inner **`EdiStreamer`**:

- Reads ISA first 106 bytes to learn **field delimiter** (byte 3) and **segment delimiter** (byte 105)
- Reads segment-by-segment
- Tracks ISA/GS/ST headers and rebuilds them on each fork
- When repetition segment count exceeds **Batch Size**, closes batch with synthetic **SE**, **GE**, **IEA** (`writeTrailer`)
- On natural SE/GE/IEA boundaries (depending on repetition segment choice), forks remaining buffer

**Repetition segment special cases:**

| Segment | Batch boundary behavior |
|---------|-------------------------|
| ST | Count ST segments per transaction set |
| GS | Count GS groups |
| ISA | Count interchanges |

---

# 4. CLM (claim) mode

When **EDI Loop Segment** = `CLM`:

- Parses HL loops: billing provider (20), subscriber (22), patient (23)
- Each **CLM** starts a claim batch including required HL prefixes
- Renumbers HL ids for standalone mini-transaction
- Builds SE/GE/IEA with computed segment counts
- One claim per synchronous transaction (`BatchSize` effectively 1)

Validation errors throw if CLM appears without ISA/GS/ST or required HL prefixes.

---

# 5. Differences from Throttled File and File Record Forking

| Module | Throttled EDI | File Record Forking EDI |
|--------|---------------|-------------------------|
| Concurrency | File + batch pools | Max tx per poll only |
| Dispatch | Synchronous per batch | Async per batch |
| Resume partial file | No — whole file in one worker | Yes — fileProgress map |
| CLM mode | Yes | No |
| Post-process timing | After all batches + sync OK | After last fork of file |

---

# 6. Differences from Throttled CSV File

Both extend `ThrottledDirectoryListener` and override `processFileStream`.

| Aspect | Throttled CSV | Throttled EDI |
|--------|---------------|---------------|
| Split unit | Text/XML lines | X12 segments |
| Validation | Optional regex | Structural trailers |
| Special modes | Header/footer | CLM claim extraction |
| Response merge | Copies Response Attributes | Checks response code only |

---

# 7. Worked example

**835 file**, RepetitionSegment = `ST`, BatchSize = 5, Concurrent Transactions = 1.

1. File picked up under Max Concurrent Files = 10
2. Each ST batch includes ISA/GS/ST headers + 5 ST loops + SE/GE/IEA
3. Five sync dispatches if file has 25 ST transactions
4. File moved to archive on success

**CLM mode:** each claim becomes one mini 837 with renumbered HL loops — suitable for per-claim downstream processing.

---

# 8. Known quirks

1. **`isLastBatch` heuristic** — `EdiStreamer.isLastBatch()` returns `index < 50` (buffer remainder) — may mis-flag IsLastBatch on large trailing buffers.
2. **Field delimiter from ISA** — assumes standard ISA layout; malformed ISA breaks parsing.
3. **Concurrent batch order** — Concurrent Transactions > 1 does not preserve batch order.
4. **Inherited On Failure tag bug** — see Throttled File doc §8.
5. **spawnTransaction** does not merge response attributes across batches (unlike CSV variant).
6. **Empty RepetitionSegment** — generic mode still runs; behavior depends on segment matching.

---

# 9. Operational recommendations

| Goal | Settings |
|------|----------|
| Per-claim 837 processing | RepetitionSegment = CLM |
| Per-ST 835/837 | RepetitionSegment = ST + BatchSize tuned |
| Ordered batches | Concurrent Transactions = 1 |
| Limit load | Lower Max Concurrent Files + batch size |

---

# 10. Source index

| Topic | Path |
|-------|------|
| EDIThrottledDirectoryListener | `com/pilotfish/eip/modules/file/throttling/EDIThrottledDirectoryListener.java` |
| ThrottledDirectoryListener | `com/pilotfish/eip/modules/file/throttling/ThrottledDirectoryListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
