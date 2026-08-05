---
title: "PilotFish LLM XL Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **evaluates and executes LLM XL documents** -- PilotFish's XML-based language for orchestrating large language model (LLM) operations within integration routes. It validates the document against the LLM XL schema and then evaluates it using the built-in XML execution engine.

![At a glance (plain English)](../../_shared/overview-images/overview-llm-xl.png){ width=95% }

- **Validates** the LLM XL document against `llmxl-final.xsd`.
- **Evaluates** the document using `XMLExecutionEvaluator`.
- **Replaces** the data stream with the evaluation output.
- **Supports** schema validation toggle and eval logging.

\newpage

# Purpose

Deep dive into **LLM XL** (`LLMXLProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-llmxl-1.0.0.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.llmxl.LLMXLProcessor` |
| Type string | `LLM XL` |
| Schema | `com/pilotfish/eip/modules/llmxl/llmxl-final.xsd` |

---

# 1. High-level behavior (`processData`)

1. Obtain `XMLEvaluationBuilderFactory` singleton.
2. Create `LLMXLEvaluationBuilder` for current transaction data.
3. Get contents via `evalXmlModuleUtil.getContents(data)` -> EIP cache.
4. Validate against `llmxl-final.xsd` schema (if validation enabled).
5. Build `XMLExecutionEvaluator` from the builder.
6. `evaluator.evaluate(new InputSource(data.getDataStream()))` -> result stream.
7. `data.setDataStream(result)`.

---

# 2. Configuration reference

Configuration is inherited from `EvalXmlModule` interface and `EvalXmlModuleUtil`:

- **Schema validation** -- `supportsValidation()` returns `true`.
- **Eval logging** -- `supportsEvalLogging()` returns `true`.

## 2.1 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

Managed by the `XMLExecutionEvaluator` and `LLMXLEvaluationBuilder` at runtime.

---

# 4. Known quirks and caveats

1. **Schema path embedded** -- `llmxl-final.xsd` is loaded from the classpath within the WAR.
2. **Builder pattern** -- the evaluation builder is transaction-scoped via the factory.
3. **LLM XL is PilotFish-specific** -- not an industry-standard XML dialect.
4. **IOException on validation** -- schema validation failures wrapped in `EIPException`.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| LLM integration | Author LLM XL documents per PilotFish LLM XL documentation |
| Debugging | Enable eval logging to trace execution steps |
| Validation | Keep schema validation on in development; consider disabling in production for speed |

---

# 6. Source index

| Topic | Path |
|-------|------|
| LLM XL processor | `com/pilotfish/eip/modules/llmxl/LLMXLProcessor.java` |
| LLM XL Evaluation Builder | `com/pilotfish/eip/modules/llmxl/LLMXLEvaluationBuilder.java` |
| Module JAR | `xcs-modules-llmxl-1.0.0.jar` |

*Deep-dive -- LLM XL Processor -- 26R1.11 -- August 2026.*
