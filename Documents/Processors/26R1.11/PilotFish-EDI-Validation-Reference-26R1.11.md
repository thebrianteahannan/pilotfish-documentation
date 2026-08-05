---
title: "PilotFish EDI Validation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **validates the ISA segment** of a raw EDI message, checking element lengths, delimiter correctness, and version-specific rules. It throws an exception listing all validation errors found.

![At a glance (plain English)](../../_shared/overview-images/overview-edi-validation.png){ width=95% }

- **Reads** the first 106 characters (ISA segment) of the raw EDI stream.
- **Validates** all 16 ISA elements for correct length and format.
- **Checks** version-specific rules for 4010 vs 5010 EDI.
- **Throws** a consolidated exception if any validation errors are found.
- **No configuration options** beyond inherited ExecuteProcessor.

\newpage

# Purpose

Deep dive into **EDI Validation** (`EdiValidationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.transform.edi.EdiValidationProcessor` |
| Type string | `EDI Validation` |
| Categories | `EDI` |

---

# 1. Conceptual model

```text
Raw EDI stream
        |
        v
  EDI Validation Processor
        |
        +-- read ISA (106 chars)
        +-- validate each ISA element
        |
        +-- errors found  -> throw EIPException with all errors
        +-- no errors     -> pass through unchanged
        |
        v
  Route continues (stream unchanged)
```

---

# 2. High-level behavior (`processData`)

1. Copy data stream to EIP cache for preservation.
2. Read first 106 characters into buffer.
3. Validate ISA segment:
   - Must start with `ISA`.
   - Element delimiter (position 3) must not be alphanumeric.
   - Must have exactly 16 elements.
   - Each element checked for correct length (ISA01=2, ISA02=10, ..., ISA13=9, etc.).
   - ISA09/10 must be numeric (date/time).
   - ISA11: version-specific (repetition delimiter in 5010, `U` in 4010).
   - ISA14: must be `0` or `1`.
   - ISA15: must be `P` or `T`.
   - ISA16: subelement and segment delimiters must not be alphanumeric.
4. If errors found, throw `EIPException` with count and all messages.
5. Reset data stream from cache. Return `data`.

---

# 3. Configuration reference


No module-specific options. Only inherited AbstractProcessor options.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**ISA-only validation** -- does not validate GS, ST, or transaction set content.

**Fixed 106-char read** -- assumes standard ISA length; non-standard EDI will fail.

**All errors collected** -- does not stop at first error; reports all violations.

**Version detection** -- reads ISA12 (version) to apply 4010 vs 5010 rules.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Intake validation | Place early in EDI routes as a gateway check |
| Full SNIP | Pair with EDI SNIP Validation processor for comprehensive validation |
| Error handling | Route exception branch can log or generate 999 rejection |


---

# 7. Source index

| Topic | Path |
|-------|------|
| EDI Validation | `com/pilotfish/eip/modules/transform/edi/EdiValidationProcessor.java` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |

*Deep-dive -- EDI Validation Processor -- 26R1.11 -- August 2026.*
