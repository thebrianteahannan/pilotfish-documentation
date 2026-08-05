---
title: "PilotFish Splunk Event Logging Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Splunk Event Logging is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-splunk-event-logging.png){ width=95% }

\newpage

# Purpose

Deep dive into **Splunk Event Logging** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-splunk-1.0.0.jar` |
| Implementation class | `com.pilotfish.eip.modules.splunk.SplunkLogEventProcessor` |
| Type string | `Splunk Event Logging` |
| Categories | `SPECIAL_PROTOCOL`, `WEB_SERVICE` |

---

# 1. High-level behavior (`processData`)

1. Configure Splunk `Service` via `SplunkHelper.configureSplunkService()`.
2. Read event string, index name, optional host and source.
3. Call `splunkService.login()`.
4. Look up the index by name; throw if not found.
5. Build `Args` with optional host and source.
6. Submit the event string to the index.
7. Return `data` unchanged.

---

# 2. Configuration reference

## 2.1 Event String

| **Tag** | `InputString` | **Tooltip** | The text to send as a Splunk event |

## 2.2 Index Name

| **Tag** | `IndexName` | **Tooltip** | The name of the index to submit to |

## 2.3 Event Host

| **Tag** | `EventHost` | **Required** | no |

## 2.4 Event Source

| **Tag** | `EventSource` | **Required** | no |

Connection settings are added via `SplunkHelper.getServiceConfigurator()`.

## 2.5 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Login per call** -- `splunkService.login()` is called every invocation.
2. **Invalid index** -- throws `EIPException` if index name does not exist.
3. **No data change** -- transaction stream passes through.

---

# 4. Source index

| Topic | Path |
|-------|------|
| Splunk Event Logging | `com/pilotfish/eip/modules/splunk/SplunkLogEventProcessor.java` |

*Deep-dive -- Splunk Event Logging Processor -- 26R1.11 -- August 2026.*
