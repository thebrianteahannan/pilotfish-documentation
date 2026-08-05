---
title: "PilotFish Splunk Search Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

The **Splunk Search Listener** logs into a Splunk instance on a schedule, runs either a **saved search** or a **custom SPL query**, waits for the search job to finish, and starts a route transaction containing the results as **XML, JSON, or CSV**.

![At a glance (plain English)](../../_shared/overview-images/overview-splunk-search-listener.png){ width=95% }

- **Polls** Splunk every **Polling Interval** (default 30 seconds).
- **Runs** saved search by name or ad hoc SPL string.
- **Returns** formatted results plus metadata attributes (count, earliest time).
- **Connects** via Splunk SDK on port 8089 with optional SSL/TLS.

\newpage

# Purpose

Deep dive into the **Splunk Search** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-splunk-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.splunk.SplunkListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SplunkListener.java` |
| Listener type string | `Splunk Search` |
| Description | `Execute a search against a Splunk instance and start a transaction with the results` |
| Categories | SPECIAL_PROTOCOL, WEB_SERVICE |

**Helper:** `SplunkHelper` — Splunk `Service` login and connection UI.

---

# 1. High-level behavior

1. **`engageListener`** parses **Polling Interval**; on failure notifies error. Schedules `doListening` every N seconds (initial delay 1 s).
2. **`doListening`**:
   - `initializeData()` + `checkRequiredData()`
   - `SplunkHelper.configureSplunkService()` → `Service.login()`
   - Branch on **Search Type**:
     - **Saved** — lookup saved search by name, `dispatch()`
     - **Custom** — `jobs.create(searchString, JobArgs NORMAL)`
   - Loop until `searchJob.isDone()` — refresh + sleep 500 ms
   - `getResults(JobResultsArgs)` → bytes via `DataUtil.readBytes`
   - Set registered attributes; `notifyListeners(bytes, attrs)`
3. **`disengageListener`** shuts down scheduler.

```text
doListening()
  login Splunk
  [Saved] getSavedSearches().get(name).dispatch()
  [Custom] jobs.create(SPL)
  while !job.isDone(): refresh; sleep(500ms)
  getResults(format, count) -> notifyListeners
```

---

# 2. Search configuration

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Search Query | `SearchString` | `""` | Required. Saved mode = saved search **name**; Custom = SPL |
| Search Type | `SearchType` | `Saved` | `Saved` or `Custom` |
| Polling Interval | `PollingInterval` | `30` | Seconds |
| Results to Return | `NumberOfResults` | `0` | `0` = all results (`Integer.MAX_VALUE` in SDK args) |
| Output Format | `OutputFormat` | `XML` | `XML`, `JSON`, or `CSV` |

Scheduler descriptor merged from `getSchedulerConfigurationDescriptor()`.

---

# 3. Splunk connection (SplunkHelper)

| Label | Tag | Default | Tab |
|-------|-----|---------|-----|
| Username | `UserName` | `""` | Connection |
| Password | `Password` | `""` | Connection |
| Hostname | `Host` | `""` | Connection |
| Connection Port | `Port` | `8089` | Connection |
| Use SSL | `SSLEnabled` | true | Advanced |
| SSL Protocol | `Protocol` | `TLSv1.2` | Advanced (when SSL) — `TLSv1.1` or `TLSv1.2` |
| Read Timeout | `ReadTimeout` | `0` | Advanced — seconds; 0 unlimited; multiplied ×1000 for SDK |
| Connect Timeout | `ConnectTimeout` | `0` | Advanced — seconds; 0 unlimited |

When SSL disabled, scheme `http`; when enabled, `https` with selected TLS protocol.

---

# 4. Transaction attributes (registered)

| Attribute | Meaning |
|-----------|---------|
| `com.pilotfish.eip.splunk.TotalResultCount` | `searchJob.getResultCount()` |
| `com.pilotfish.eip.splunk.EarliestResult` | `searchJob.getEarliestTime()` |
| `com.pilotfish.eip.splunk.ResultFormat` | Output format choice |
| `com.pilotfish.eip.splunk.SearchType` | Saved or Custom |

---

# 5. Output format mapping

| Output Format | JobResultsArgs.OutputMode |
|---------------|---------------------------|
| XML | XML |
| JSON | JSON |
| CSV | CSV |

`args.setCount`: 0 → `Integer.MAX_VALUE`; else configured **Results to Return**.

---

# 6. Worked example

Configuration: Host `splunk.corp.local`, Port 8089, SSL true TLSv1.2, Saved search `daily_errors`, Polling 300, Output JSON, Results 100.

Every 5 minutes: login, dispatch saved search, wait for completion, return up to 100 JSON results with count/earliest attributes.

---

# 7. Known quirks

1. **Blocking poll loop** inside `doListening` — long-running searches block scheduler thread (no overlap protection).
2. **500 ms sleep** between job refresh calls — fixed regardless of search size.
3. **Saved search missing** throws `EIPException` with clear message.
4. **Immediate save** enabled on descriptor.
5. **Login every poll** — no session reuse across cycles in listener code.

---

# 8. Operational recommendations

| Goal | Settings |
|------|----------|
| Reduce Splunk load | Increase Polling Interval; narrow SPL; cap NumberOfResults |
| Machine-readable downstream | Output JSON |
| Legacy analytics | Output XML |
| Secure | SSLEnabled true, TLSv1.2, service account with least privilege |
| Long searches | Consider shorter polling + accelerated saved searches in Splunk |

---

# 9. Inherited AbstractListener options

Standard base configuration plus scheduling tabs from AbstractListener.

---

# 10. Source index

| Topic | Path |
|-------|------|
| SplunkListener | `com/pilotfish/eip/modules/splunk/SplunkListener.java` |
| SplunkHelper | `com/pilotfish/eip/modules/splunk/SplunkHelper.java` |

*Deep-dive documentation from WAR decompile — Splunk Search — 26R1.11 — August 2026.*
