---
title: "PilotFish Redis Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **scheduled Redis command runner**. On each polling interval it reads a Redis-XML document, connects to your Redis server, executes the commands defined in the XML, and starts a transaction with the output.

![At a glance (plain English)](../../_shared/overview-images/overview-redis-listener.png){ width=95% }

- **Polls** on interval and executes a Redis-XML input file.
- **Connects** to Redis host/port with optional password and SSL.
- **Validates** document against `redis_schema.xsd` when enabled.
- **Emits** one transaction per poll when evaluation produces output.

\newpage

# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-redis-1.0.2.jar` |
| Implementation class | `com.pilotfish.eip.modules.redis.RedisXmlListener` |
| Extends | `AbstractEvalXmlListener` |
| Listener type string | `Redis` |
| Description | `Parse the Redis XML and execute the commands against a Redis system.` |
| Schema | `com/pilotfish/eip/modules/redis/redis_schema.xsd` |

**Related:** `RedisModuleUtil`, `RedisXmlEvaluationBuilder`, `AbstractEvalXmlListener`.

---

# 1. High-level behavior

Same EvalXML polling lifecycle as API XL:

1. Schedule at **Polling Interval** (seconds × 1000 ms).
2. Load **Input File** -> optional validate -> **`evaluateXml`**.
3. Build `RedisXmlEvaluationBuilder`, configure via `RedisModuleUtil.configureBuilder`.
4. Execute Redis commands; copy result to cache; dispatch if `hasOutput`.

---

# 2. Configuration reference


## EvalXML base options (AbstractEvalXmlListener + EvalXmlModuleUtil)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling Interval | `PollingInterval` | `5` | Seconds between executions; first run delayed 1s |
| Input File | `InputFile` | `""` | Required; API XL / Redis-XML document |
| Validate XML | `ValidateXml` | false | Validates against module XSD before execute |
| Cache Schema | `CacheSchema` | false | Visible when Validate XML true |
| Evaluation Logging | `EvaluationLogging` | false | Debug tab; may log sensitive data |
| Cache Type | `CacheType` | Default Cache | Default / Memory / File / Segment |

**Polling nuance:** `AbstractEvalXmlListener.engageListener` multiplies interval by 1000 and schedules in **milliseconds** (unlike `HttpGetListener` which uses seconds directly).

**Dispatch:** If evaluation produces no output (`hasOutput` false), no transaction is emitted (DEBUG log only).


## Module-specific (RedisModuleUtil)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Redis Host | `RedisHost` | `""` | Required |
| Redis Port | `RedisPort` | `6379` | Required (stored as string, parsed int) |
| Database Number | `DatabaseNum` | `0` | Valid 0-15 per tooltip |
| Password | `RedisPassword` | `""` | Optional |
| Use SSL | `UseRedisSSL` | false | SSL connection |

---

# 3. Runtime algorithms

- **Port parsing:** `Integer.parseInt` on RedisPort string -- invalid port throws on poll.
- **Evaluation logging** passed to builder from `EvaluationLogging` config.
- **Error message:** `"Error parsing and evaluating Redis-XML contents"` on failure.

---

# 4. Transaction attributes

No registered design-time attributes. Output stream contains Redis command results as XML/bytes from evaluator.

---

# 5. Known quirks

1. **Same silent skip** when no output produced (EvalXML pattern).
2. **Database number** UI says 0-15 (Redis default DB count); cluster deployments may differ.
3. **supportsValidation** and **supportsEvalLogging** both true.
4. No Help ID in decompiled class (console help may use type name).

---

# 6. Operational recommendations

| Goal | Settings |
|------|----------|
| Secure Redis | Use SSL + password |
| Debug commands | Evaluation Logging true (short-lived) |
| Strict documents | Validate XML + Cache Schema |
| Separate logical DBs | Database Number per listener |


# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity, Scheduling tabs):

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |
| Throttling Mode | `ThrottlingMode` | None |
| Throttling Mechanism | `ThrottlingMechanism` | Blocking |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` | `1` |
| Timed Emission Interval | `ThrottlingTimedInterval` | `1` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` | `60` |
| Enable Inactivity Monitor | `CheckInactivity` | false |
| Min. Transactions to Expect | `InactivityTransactionCount` | `1` |
| Monitoring Interval | `InactivityPolling` | `500` |
| Excluded Days / Dates | `InactivityExcludedDays`, `InactivityExcludedDates` | `""` |
| Start / End schedule | Scheduler items | -- |

Scheduling uses Quartz cron when configured; polling listeners also honor engage/disengage lifecycle.


---

# 7. Source index

| Topic | Path |
|-------|------|
| RedisXmlListener | `com/pilotfish/eip/modules/redis/RedisXmlListener.java` |
| RedisModuleUtil | `com/pilotfish/eip/modules/redis/RedisModuleUtil.java` |
| AbstractEvalXmlListener | `com/pilotfish/eip/evalxml/AbstractEvalXmlListener.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*
