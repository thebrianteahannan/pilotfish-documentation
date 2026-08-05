---
title: "PilotFish Validation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Validates a data stream using defined Validation Model.

![At a glance (plain English)](../../_shared/overview-images/overview-validation.png){ width=95% }

- **Copy transaction stream to EIP cache.**
- **Instantiate validation reporter (HtmlValidationReporter by default or custom cla**...
- **Load DataModel from configuration (model files or factory).**
- **If model not found: throw ValidationException.**

\newpage

# Purpose

Deep dive into **Validation** (`ValidationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `eip-core (validation package)` |
| Implementation class | `com.pilotfish.eip.validation.ValidationProcessor` |
| Type string | `Validation` |
| Categories | `VALIDATION` |

---

# 1. High-level behavior (`processData`)

1. Copy transaction stream to EIP cache.
2. Instantiate validation reporter (HtmlValidationReporter by default or custom class).
3. Load DataModel from configuration (model files or factory).
4. If model not found: throw ValidationException.
5. Execute model.validate(data, cachedStream, reporter).
6. Get results string from reporter.
7. If errors found AND throwExceptionOnError: throw EIPException with results.
8. If replaceOnError mode: replace stream with results only if erroneous.
9. If passthrough mode: store results + isErroneous as attributes, keep original stream.
10. Otherwise: replace stream with validation results.

Configuration is done via graphical configuration panel (not standard CCP).

---

# 2. Configuration reference

## 2.1 Model

| Property | Value |
|----------|-------|
| **UI label** | Model |
| **Tag** | `(graphical config)` |
| **Type** | DataModel selection |
| **Default** | `none` |
| **Nuance** | The validation model to execute |

## 2.2 Model Files

| Property | Value |
|----------|-------|
| **UI label** | Model Files |
| **Tag** | `(graphical config)` |
| **Type** | File list |
| **Default** | `empty` |
| **Nuance** | Model definition files |

## 2.3 Throw Exception on Error

| Property | Value |
|----------|-------|
| **UI label** | Throw Exception on Error |
| **Tag** | `(graphical config)` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Throw EIPException if validation fails |

## 2.4 Replace on Error

| Property | Value |
|----------|-------|
| **UI label** | Replace on Error |
| **Tag** | `(graphical config)` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Replace stream with error report only when validation fails |

## 2.5 Passthrough Mode

| Property | Value |
|----------|-------|
| **UI label** | Passthrough Mode |
| **Tag** | `(graphical config)` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Keep original stream, store report as attributes |

## 2.6 Validation Reporter

| Property | Value |
|----------|-------|
| **UI label** | Validation Reporter |
| **Tag** | `(graphical config)` |
| **Type** | Class name |
| **Default** | `HtmlValidationReporter` |
| **Nuance** | Reporter implementation class |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

Sets (passthrough mode): com.pilotfish.eip.ValidationReport (String), com.pilotfish.eip.ValidationErroneous (Boolean)

---

# 4. Known quirks and caveats

1. Uses graphical configuration (supportsGraphicalConfiguration=true) -- not standard CCP table.
2. Configuration read/write via ValidationProcessorConfiguration.readConfiguration/storeConfiguration.
3. HtmlValidationReporter generates HTML output by default.
4. Custom reporters must extend AbstractValidationReporter.
5. Critical exceptions during validation are caught but result in empty output.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Error handling | Use throwExceptionOnError for stop-on-fail validation gates |
| Audit trail | Use passthrough mode to validate without altering the data stream |
| Custom reporters | XMLValidationReporter available for machine-readable output |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Validation processor | `com/pilotfish/eip/validation/ValidationProcessor.java` |
| Module JAR | `eip-core (validation package)` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Validation Processor -- 26R1.11 -- August 2026.*