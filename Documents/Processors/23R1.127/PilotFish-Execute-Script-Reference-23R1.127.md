---
title: "PilotFish Execute Script Processor -- Complete Reference (23R1.127 WAR)"
author: "Derived from decompiled eip.war.hs.23R1.127"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **custom logic** step. You provide a script file (for example JavaScript or Python, depending on what is installed). PilotFish runs it with access to the transaction's labels, optional arguments, and then uses the script's result as the new message content.

![At a glance (plain English)](../../_shared/overview-images/overview-execute-script.png){ width=95% }

- **Runs** a script in an installed GraalVM language.
- **Gives the script** access to transaction attributes (default name: `attributes`).
- **Passes** optional key/value arguments into the script.
- **Writes back** the script result as the new transaction message (plus optional named result fields).

\newpage

# Purpose

This document is a **deep dive** into the **Execute Script** processor as shipped in **`eip.war.hs.23R1.127`**: how it runs GraalVM polyglot scripts against a transaction, passes arguments and attributes into the script context, captures stdout/stderr/debug logs, and writes results back to the transaction stream and attributes.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.23R1.127` |
| Module JAR | `modules-graalvm-23R1-SNAPSHOT.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.graalvm.ExecuteScriptProcessor` |
| Decompiled path | `war-pipeline/decompiled/eip-23R1.127/.../ExecuteScriptProcessor.java` |
| Processor type string | `Execute Script` |
| Description | `Runs a script written in an installed GraalVM language` |
| Categories | (module lives under GraalVM packaging; no extra Category list in this class) |

**Related APIs:**

| Component | Role |
|-----------|------|
| GraalVM `Context` / `Engine` / `Value` | Polyglot execution |
| `TransactionData` / `TransactionAttributes` | Input bindings and output attributes |
| `EIPCacheManager` | Buffers for out / err / debug log streams |
| `AbstractProcessor` | Conditional execution base option |
| `ConfigurationManager.getValueFor` | Resolves argument table values (literals / expressions) |

> Derived from WAR bytecode (CFR). Language choices are discovered at class-load time from the embedded GraalVM engine.


**Comparison with 26R1.11:** Decompiled `ExecuteScriptProcessor` for 23R1.127 is behaviorally the same as 26R1.11 (same tags, defaults, Graal context setup, attribute binding, result export prefix `com.pilotfish.script.member.`, and error wrapping). Packaging differs (`modules-graalvm-23R1-SNAPSHOT.jar` vs `xcs-modules-graalvm-1.0.1.jar`). Verify installed Graal languages on the 23R1 runtime independently.


---

# 1. High-level behavior

1. Read configured **language**, **script file**, **attribute reference name**, **argument table**, and **debug** flag.
2. Resolve each argument **Value** cell through `ConfigurationManager.getValueFor(...)` (supports transaction-aware expressions), collect into a `String[]`.
3. Load the entire script file into a String (`FileReader` + `IOUtils.toString`).
4. Build a GraalVM `Context` with:
   - `allowAllAccess(true)`
   - `out` / `err` redirected to EIP caches
   - `arguments(lang, argsArray)` for the selected language
   - optional `log.level=FINE` + log handler when debug enabled
5. Bind the transaction's `TransactionAttributes` object into the script bindings under the configured name (default `attributes`).
6. `context.eval(lang, script)` -> `Value result`.
7. Emit cache contents to module log (debug / error / info as appropriate).
8. For each member key on `result`, set transaction attribute `com.pilotfish.script.member.{key}` to `result.getMember(key).toString()`.
9. Replace transaction data stream with `StringInputStream(result.toString())`.
10. On any failure: `EIPException("Failed to run script", cause)`.

---

# 2. Configuration reference

From `ExecuteScriptProcessor.getConfigurationDescriptor()` (plus `AbstractProcessor` super).

## 2.1 Language

| Property | Value |
|----------|-------|
| **UI label** | Language |
| **Tag** | `language` |
| **Type** | Multiple choice |
| **Choices** | Keys from `Engine.newBuilder().build().getLanguages()` at **class static init** |
| **Default** | Index `0` (first language returned by the engine) |
| **Tooltip** | Scripting language to run |

**Nuances:**

- Languages are **not** a hard-coded Java list in the module; they depend on which Graal languages are installed in the runtime that loaded this class.
- Static initializer comment in source: languages must be registered here to avoid classloader issues.
- Typical installs may expose `js`, `python`, etc., but **document what your WAR/runtime actually lists** in eiConsole.
- Changing Graal language packs without restarting may not refresh this list until class reload.

## 2.2 Script File

| Property | Value |
|----------|-------|
| **UI label** | Script File |
| **Tag** | `ScriptFile` |
| **Type** | File path (required) |
| **Default** | `""` |
| **Tooltip** | Script file to load |

**Nuances:**

- Resolved via `manager.getFile(SCRIPT_FILE_TAG, data, loader)` (route / resource loader aware).
- Entire file is read as characters with `FileReader` (platform default charset) -- prefer UTF-8 scripts and beware binary.
- Missing/unreadable file surfaces as `Failed to run script` wrapping the IO cause.

## 2.3 Attribute Reference

| Property | Value |
|----------|-------|
| **UI label** | Attribute Reference |
| **Tag** | `scriptAttributeReference` |
| **Type** | String (required) |
| **Default** | `attributes` |
| **Tooltip** | Object name used in script to reference PilotFish transaction attribute object |

**Nuances:**

- Bound with `context.getBindings(lang).putMember(attributesRef, data.getAttributes())`.
- Scripts can read/write PilotFish attributes through this host object (Graal polyglot host access is enabled via `allowAllAccess(true)`).
- Choose a name that does not collide with script locals; default `attributes` is conventional.

## 2.4 Arguments

| Property | Value |
|----------|-------|
| **UI label** | Arguments |
| **Tag** | `arguments` |
| **Type** | Table (Key / Value) |
| **Default** | `""` |
| **Table** | Name column **Key**, value column **Value**; repeating keys **not** allowed; empty keys **not** allowed |
| **Tooltip** | Arguments to pass into the script |

**Nuances:**

- Parsed with `TableConfigurationItem.convertUnparsedInputToMetaObject`.
- Each **Value** is resolved with `ConfigurationManager.getValueFor(pair.getValue(), data, manager.getContext())` then `String.valueOf(...)`.
- Passed into Graal as `Context.Builder.arguments(lang, argsArray)` -- language-specific argv semantics (e.g. JS may expose them differently than Python).
- Only the **Value** column is placed in `argsArray`; **Key** is for human labeling / uniqueness in the UI table, not automatically injected as named bindings (unless the language maps argv that way).

## 2.5 Enable Debug Output

| Property | Value |
|----------|-------|
| **UI label** | Enable Debug Output |
| **Tag** | `debugLogging` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | Enables `FINE` level debug logging for the selected language |

**Nuances:**

- Sets context option `log.level` = `FINE` and routes Graal log handler to an EIP cache.
- After eval, if that cache has bytes, contents are written to the **module logger at DEBUG**.
- Separately, script **stderr** cache -> module logger **ERROR**; **stdout** cache -> module logger **INFO** (always, not only when debug is on).

---

# 3. Inherited AbstractProcessor options

| Tag | Default | Tab |
|-----|---------|-----|
| `ExecuteProcessor` | `true` | Conditional execution |

Localized label/tooltip from `AbstractProcessor.ConditionalExecution.*`. When conditional execution evaluates false, the processor is skipped.

---

# 4. Runtime details

## 4.1 Context security / access

```text
Context.newBuilder()
  .allowAllAccess(true)
  .err(errCache.getOutputStream())
  .out(outCache.getOutputStream())
  .arguments(lang, argsArray)
  [+ debug log options]
```

**`allowAllAccess(true)`** is a major operational nuance: scripts can reach host Java APIs according to Graal's all-access policy. Treat script files as **trusted code** equivalent to custom processors.

## 4.2 Attribute injection

```text
context.getBindings(lang).putMember(attributesRef, data.getAttributes())
```

The live `TransactionAttributes` map is visible to the script under the configured name.

## 4.3 Result handling

After `Value result = context.eval(lang, script)`:

1. **Member export:** for each `result.getMemberKeys()` entry `member`:
   - `data.getAttributes().setAttribute("com.pilotfish.script.member." + member, result.getMember(member).toString())`
2. **Data stream:** `data.setDataStream(new StringInputStream(result.toString()))`

**Nuances:**

- Constant prefix: `com.pilotfish.script.member.` (`SCRIPT_DATA_MEMBER_ATTRIBUTE_PREFIX`).
- `result.toString()` becomes the **entire** new transaction payload (String). Large or binary-oriented results are stringified -- plan accordingly.
- Member export uses `.toString()` on each member value (not raw host objects).
- If the language result has no member keys, only the stream replacement from `result.toString()` applies.

## 4.4 Logging side channels

| Cache | When written to module log | Level |
|-------|----------------------------|-------|
| Debug / Graal log handler | Debug enabled and bytes available | DEBUG |
| `err` | Bytes available | ERROR |
| `out` | Bytes available | INFO |

Availability checks use `InputStream.available() > 0` (may be imperfect for some stream implementations).

## 4.5 Error wrapping

Any `Throwable` from load/eval/IO becomes:

`new EIPException("Failed to run script", t)`

---

# 5. Worked examples (conceptual)

## 5.1 JavaScript: read an attribute and return JSON text

- Language: `js` (if installed)
- Attribute Reference: `attributes`
- Script uses host object `attributes.getAttribute("com.acme.OrderId")` (exact API depends on polyglot host access to the Java object)
- Return value string becomes the new transaction data
- Any returned object members also land under `com.pilotfish.script.member.*`

## 5.2 Pass CLI-style arguments

Arguments table:

| Key | Value |
|-----|-------|
| mode | `recalc` |
| limit | `${someTransactionExpression}` |

Resolved values are passed as the language argv array via `arguments(lang, argsArray)`.

## 5.3 Debug a failing script

Enable **Enable Debug Output**, reproduce, inspect module log for FINE Graal logs plus stderr/stdout captures.

---

# 6. Known quirks and caveats

1. **Language list is runtime-dynamic** -- docs cannot assume a fixed set across all deployments.
2. **Full-file read with `FileReader`** -- charset = JVM default.
3. **`allowAllAccess(true)`** -- high privilege; restrict who can edit script files / routes.
4. **Result always stringified into the data stream** -- not suitable as a silent side-effect-only step unless the script returns the prior payload intentionally.
5. **Member attributes overwrite** keys with the same `com.pilotfish.script.member.*` names on each run.
6. **Argument Keys are not automatic named bindings** -- only Values go to `arguments(lang, ...)`.
7. **Static Engine build at class init** may fail or yield an empty language list if Graal is misinstalled; that breaks configuration choices.
8. Class lives in `modules-graalvm`; absence of that JAR means the processor is unavailable.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Deterministic language choice | Pin Graal language packs in the platform install; verify Language dropdown on the target WAR |
| Safe scripting | Treat scripts like code deployables; code review; avoid untrusted script paths |
| Keep original payload | Have the script return the original data (e.g. read stream elsewhere / pass through) or save/restore with Data Attribute Swapper around this stage |
| Capture structured outputs | Return an object with members; read `com.pilotfish.script.member.*` downstream |
| Troubleshooting | Enable Debug Output; also check INFO/ERROR for stdout/stderr |
| Expressions in args | Use ConfigurationManager-capable Value cells for dynamic args |

---

# 8. Source index (this WAR)

| Topic | Path |
|-------|------|
| Execute Script processor | `war-pipeline/decompiled/eip-23R1.127/com/pilotfish/eip/modules/graalvm/ExecuteScriptProcessor.java` |
| Module JAR | `war-pipeline/jars/eip-23R1.127/modules-graalvm-23R1-SNAPSHOT.jar` |
| AbstractProcessor | `war-pipeline/decompiled/eip-23R1.127/com/pilotfish/eip/extend/AbstractProcessor.java` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.23R1.127
  -> modules-graalvm-23R1-SNAPSHOT.jar
  -> CFR decompile
  -> Documents/Processors/23R1.127/PilotFish-Execute-Script-Reference-23R1.127.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Execute Script -- 23R1.127 -- July 2026.*
