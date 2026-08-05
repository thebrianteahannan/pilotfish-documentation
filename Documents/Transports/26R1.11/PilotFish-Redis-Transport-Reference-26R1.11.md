---
title: "PilotFish Redis Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **Redis command runner driven by Redis-XML**. Instead of dumping raw bytes to Redis, the transaction body is a Redis-XML document that the transport validates (optional), evaluates against your Redis server, and optionally forwards results to a Programmable listener.

![At a glance (plain English)](../../_shared/overview-images/overview-redis-transport.png){ width=95% }

- **Parses** Redis-XML from the transaction stream (EvalXML transport pattern).
- **Connects** to Redis host/port/db with optional password and SSL.
- **Supports** XSD validation (`redis_schema.xsd`) and evaluation logging.
- **May trigger** a Response Listener when evaluation produces output.

\newpage

# Purpose

Deep dive into the **Redis** transport (`RedisXmlTransport`): EvalXML sendData lifecycle, RedisModuleUtil connection options, evaluation builder wiring, and response listener triggering.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-redis-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.redis.RedisXmlTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../RedisXmlTransport.java` |
| Transport type string | `Redis` |
| Description | `Parse the Redis XML and execute the commands against a Redis system.` |

| Category | `(EvalXML / Redis)` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

Extends `AbstractEvalXmlTransport` (not plain AbstractTransport execute-only path).

```text
sendData (AbstractEvalXmlTransport)
  checkRequiredData
  getContents(stream) -> Cache
  [ValidateXml?] validateSchema
  evaluateXml -> RedisXmlEvaluationBuilder + RedisModuleUtil.configureBuilder
  [hasOutput && ResponseListener?] TriggerableListenerUtils.trigger(...)
  setTransactionStateComplete
```


---

# 2. High-level behavior

### AbstractEvalXmlTransport.sendData

1. Read ValidateXml + Response Listener name.
2. `hasOutput` ThreadLocal starts `true`.
3. Cache XML contents from transaction; optional schema validate.
4. Call `RedisXmlTransport.evaluateXml`.
5. If `hasOutput` and Response Listener non-empty -> trigger Programmable listener with resulting stream + attributes.
6. If no output -> DEBUG log only (still completes successfully unless exception).
7. IOException loading contents -> error state + EIPException.

### RedisXmlTransport.evaluateXml

1. New `RedisXmlEvaluationBuilder` via factory.
2. `RedisModuleUtil.configureBuilder` sets host/port/db/password/ssl/evalLogging.
3. `evaluator.evaluate(InputSource)` -> set data stream to result.
4. Capture `builder.hasOutput()` into ThreadLocal.
5. Exceptions -> `EIPException("Error parsing and evaluating Redis XML contents")`.

`executeTransport` only calls `super.executeTransport` (empty AbstractTransport stub) -- **real work is in overridden sendData**.


---

# 3. Configuration reference

## 3.1 EvalXML base (AbstractEvalXmlTransport + EvalXmlModuleUtil)

| UI label | Tag | Default | Notes |
|----------|-----|---------|-------|
| Validate XML | `ValidateXml` | false | Uses module XSD |
| Cache Schema | `CacheSchema` | (util) | Typically paired with validation |
| Evaluation Logging | `EvaluationLogging` | false | Passed to Redis builder |
| Cache Type | `CacheType` | Default Cache | Content caching strategy |
| Response Listener | `ResponseListener` | `""` | Programmable listener receiving evaluation output |

Schema path: `com/pilotfish/eip/modules/redis/redis_schema.xsd`.

`supportsValidation()` / `supportsEvalLogging()` both return true.

## 3.2 RedisModuleUtil options

| UI label | Tag | Default | Required | Nuances |
|----------|-----|---------|----------|---------|
| Redis Host | `RedisHost` | `""` | Yes | Connection host/URL |
| Redis Port | `RedisPort` | `6379` | Yes | Stored string; `Integer.parseInt` in configureBuilder |
| Database Number | `DatabaseNum` | `0` | Yes | Tooltip 0-15 |
| Password | `RedisPassword` | `""` | No | Blank if none |
| Use SSL | `UseRedisSSL` | false | No | SSL connection |



## Inherited AbstractTransport lifecycle

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On any exception: `setTransactionStateError()` then wrap as `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` defaults to `false`. Redis (EvalXML) overrides `sendData` and does not re-wrap through the AbstractTransport path in the same way (see Redis section).


---

# 4. Runtime algorithms

### Port parsing

`Integer.parseInt(manager.getStringValue("RedisPort", data))` -- non-numeric port fails at evaluation time.

### Output gating

If Redis-XML produces no output (`hasOutput` false), Response Listener is **not** triggered, but transaction still completes successfully.


---

# 5. Transaction attributes

No module-registered design-time attributes. Output is the evaluation result stream; Response Listener receives a clone/path via `TriggerableListenerUtils.trigger`.


---

# 6. Worked example

Transaction body is Redis-XML defining SET/GET commands; Host `redis.local`, DB `0`, Validate XML true, Response Listener `RedisResults`:

1. Transport validates XML against redis_schema.xsd.
2. Executes commands on Redis.
3. If builder reports output, triggers Programmable listener `RedisResults` with the result stream.


---

# 7. Known quirks and caveats

1. **Not a byte dump transport** -- invalid Redis-XML fails; raw payloads must be wrapped as Redis-XML.
2. **sendData override** bypasses AbstractTransport.executeTransport error wrapping pattern partially (manages state itself).
3. Invalid RedisPort throws during configure/evaluate, not at config completeness time.
4. Related listener uses nearly identical RedisModuleUtil options.


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Secure Redis | SSL + password |
| Strict docs | Validate XML enabled |
| Capture results | Set Response Listener Programmable target |
| Debug | Temporary Evaluation Logging |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Redis transport | `com/pilotfish/eip/modules/redis/RedisXmlTransport.java` |
| Redis module util | `com/pilotfish/eip/modules/redis/RedisModuleUtil.java` |
| EvalXML transport base | `com/pilotfish/eip/evalxml/modules/AbstractEvalXmlTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-redis-1.0.2.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-redis-1.0.2.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Redis-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Redis Transport -- 26R1.11 -- August 2026.*
