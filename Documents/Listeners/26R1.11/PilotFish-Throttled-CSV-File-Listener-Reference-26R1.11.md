---
title: "PilotFish Throttled CSV File Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This extends **Throttled File** for **CSV files**. After a file is selected under the concurrency limits, the listener splits it into line batches (or XML rows), runs each batch **synchronously** through the route, and only then finishes archive/delete handling for the whole file.

![At a glance (plain English)](../../_shared/overview-images/overview-throttled-csv-file-listener.png){ width=95% }

- **Inherits** throttled directory polling, sorting, and concurrent file caps.
- **Splits** each CSV into chunks of N lines per message.
- **Optionally converts** batches to XML with column attributes.
- **Can validate** entire file against column regex patterns before processing.

\newpage

# Purpose

Deep dive into **Throttled CSV File** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-throttling-1.0.4.jar` |
| Class | `com.pilotfish.eip.modules.file.throttling.CSVThrottledDirectoryListener` |
| Extends | `ThrottledDirectoryListener` |
| Type string | `Throttled CSV File` |

**See also:** [`PilotFish-Throttled-File-Listener-Reference-26R1.11.md`](PilotFish-Throttled-File-Listener-Reference-26R1.11.md) for shared Basic / Sorting / Completion / Throttling tabs.

---

# 1. High-level behavior

1. Base class poll selects CSV files (same regex, sort, concurrency rules).
2. Worker copies entire file to cache (base behavior), then **`processFileStream` override**:
   - Count total lines in file
   - Optionally validate all data rows against column regex patterns
   - Emit batches of **Lines per Message** lines
   - Each batch: synchronous dispatch with timeout; accumulate response attributes
3. When all batches for file complete successfully, base class **On Completion** runs (move/delete/keep).
4. Optional **Concurrent Transactions** > 1 processes multiple batches in parallel (**order not guaranteed**).

Batch attributes set on each dispatch:

| Attribute | Meaning |
|-----------|---------|
| `com.pilotfish.BatchNumber` | 1-based batch index |
| `com.pilotfish.BatchSize` | Configured lines per message |
| `com.pilotfish.IsLastBatch` | true on final batch of file |
| `com.pilotfish.LineCount` | Lines in this batch |
| `com.pilotfish.TotalLineCount` | Total lines in file |

**Response Attributes** (Advanced list): attribute keys copied from each batch response into listener context for subsequent batches (except batch metadata keys).

---

# 2. CSV-specific configuration

| Label | Tag | Default | Tab |
|-------|-----|---------|-----|
| Lines per Message | `LinesPerMessage` | 1000 | Basic |
| Concurrent Transactions | `ConcurrentTransaction` | 1 | Basic |
| Character Encoding | `Encoding` | UTF-8 | Basic |
| Convert to XML | `ConvertToXML` | false | Conversion |
| Delimiter | `Delimiter` | `,` | Conversion (when XML) |
| Expecting Quotes | `QuotedValues` | false | Conversion |
| Columns | `Columns` | `c1` | Conversion (comma list) |
| Header Option | `HeaderOption` | Skip | Skip / Repeat |
| # of Header Lines | `SkipHeaderLines` | 0 | Conversion |
| Footer Lines to Skip | `SkipFooterLines` | 0 | Conversion |
| Validate Contents | `ValidateCSV` | false | Conversion |
| Column Patterns | `ColumnPatterns` | `""` | When validate enabled |
| Response Attributes | `ResponseAttributes` | `""` | Advanced |

**Header Option Repeat:** header lines included in each XML/text batch (not counted toward line limit in XML path logic).

**Validate CSV:** full-file scan; column count must match **Columns** list; each cell must match corresponding regex (comma-separated patterns, `\,` escape supported).

---

# 3. Processing modes

## 3.1 Plain text batches (`ConvertToXML` = false)

- BufferedReader line loop with header/footer skipping
- Writes lines + `\n` to cache per batch
- Same spawn/wait pattern as XML path

## 3.2 XML conversion (`ConvertToXML` = true)

- OpenCSV parser with delimiter, quote handling
- Rows become `<Row index="..." columns="..." colName="value" ... />` inside `<CSV>...</CSV>`
- XML-escaped attribute values

**Dialect guide:** `PilotFish-CSV-XML-Guide-26R1.11.md` — compares this `<CSV>/<Row>` shape with CSV Transformation’s `XCSData` / `XCSRecord` dialect.

---

# 4. Concurrency model

Internal `FixedThreadPool(ConcurrentTransaction)` **per file** (separate from base **Max Concurrent Files**):

- Blocks spawning when active batch threads == pool size
- `checkResults` waits for futures; merges response attributes
- `checkResponseCode` on each completed batch
- Null response → `Transaction response timeout or failure`

---

# 5. Differences from Throttled File (base)

| Feature | Throttled File | Throttled CSV File |
|---------|----------------|-------------------|
| Payload | Whole file one sync tx | Many sync txs per file |
| `processFileStream` | Single dispatch | Line/XML batching |
| Extra config | — | Lines, encoding, CSV/XML conversion |
| Batch attributes | — | BatchNumber, LineCount, etc. |

Shared: polling, sorting, file-level concurrency, completion/failure file actions, TrackingID on outer file attributes (cloned per batch).

---

# 6. Worked example

**File:** 5000 data lines + 1 header, Lines per Message = 1000, Concurrent Transactions = 1, Convert to XML = false.

1. File admitted under Max Concurrent Files
2. Five synchronous batches dispatched sequentially
3. Batch 5 has `IsLastBatch=true`
4. On Completion moves file to archive directory

With **Concurrent Transactions = 3**, batches 2–4 may overlap — downstream must tolerate out-of-order batch numbers if ordering matters.

---

# 7. Known quirks

1. **Double read of stream** — line count pass consumes stream; processing reopens from cache copy (base copies file first — OK).
2. **Plain-text path runs after XML block** — if ConvertToXML true, XML path should complete; decompiled structure has separate branches (XML returns from try; text path follows for non-XML).
3. **Column label vs Columns tag** — UI label "Delimiter" uses tag `Delimiter` same as internal CSV delimiter constant name.
4. **Inherited On Failure tag bug** — see Throttled File doc §8.
5. **Concurrent Transactions** pool shut down with `shutdownNow` in finally — in-flight batches may be interrupted on parse errors.

---

# 8. Operational recommendations

| Goal | Settings |
|------|----------|
| Strict CSV shape | Validate Contents + Column Patterns |
| Downstream XML | Convert to XML + column names |
| Ordered processing | Concurrent Transactions = 1 |
| Carry state across batches | Response Attributes list |

---

# 9. Source index

| Topic | Path |
|-------|------|
| CSVThrottledDirectoryListener | `com/pilotfish/eip/modules/file/throttling/CSVThrottledDirectoryListener.java` |
| ThrottledDirectoryListener | `com/pilotfish/eip/modules/file/throttling/ThrottledDirectoryListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
