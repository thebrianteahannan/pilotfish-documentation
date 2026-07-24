# Deep-dive documentation standard (WAR pipeline)

Every listener, processor, and transport documented from a WAR must meet this bar.
Thin option catalogs alone are **not** sufficient.

## Required quality

Match the depth of the Directory Listener deep dive, **and** open with a non-technical summary:

0. **At a glance (plain English) -- REQUIRED first content page**
   - Short paragraph a business / ops reader can understand (no class names).
   - One visual diagram (flowchart / boxes) showing what the module does end-to-end.
   - 3–5 plain-language bullets.
   - Keep it to roughly **one PDF page**, then `\newpage` before technical content.
   - Store shared overview art under `Documents/_shared/overview-images/` and reference with a relative path.
1. **Provenance header** -- WAR filename, version, JARs, decompiler, class FQCN, type string, description.
2. **High-level behavior** -- numbered lifecycle from engage/dispatch through completion.
3. **Per-option reference** -- for each configuration item: label, **stored property tag**, type, default, tooltip, tab, dependencies, and **nuances** (failure modes, units, edge cases).
4. **Inherited / base options** -- fully expand AbstractListener / AbstractProcessor / AbstractTransport contributions (not one-liners).
5. **Runtime algorithms** -- accept filters, dispatch paths, sync vs async, post-process timing, quotas, sorting order quirks.
6. **Transaction attributes** -- registered keys + runtime-only keys.
7. **Worked example** where quotas / branching matter.
8. **Known quirks** recovered from method bodies (even without source comments).
9. **Operational recommendations**.
10. **Source index** pointing at `war-pipeline/decompiled/eip-VERSION/...`.

Optional: version-matched eiConsole screenshots via freeform capture inbox.

## Pipeline steps (every module)

```text
1. Unpack WAR (01)
2. Select JARs containing the module + base class (02)
3. Decompile with CFR (03)
4. Extract machine catalog JSON (labels/tags/defaults/attrs) (04*)
5. DEEP DIVE render / author Markdown to this standard (05* / agent)
6. Pandoc PDF into `Documents/{Listeners|Processors|Transports|General}/{XCS|<WARVERSION>}/`
7. Never overwrite a differently-sourced comparison doc without renaming
```

\* Catalog scripts are module-specific today (`04-extract-directory-listener-catalog.py`).
For new modules: copy the extract pattern, then produce a **deep** Markdown (agent-authored from decompile is expected).

## Discovering modules in a WAR

```bash
./scripts/discover-eip-modules.sh 26R1.11
```

Lists classes extending / implementing Listener, Processor, Transport patterns under decompiled or JAR indexes.

## Agent instructions (Cursor)

When the user asks to document a module from a WAR version:

1. Ensure that version is unpacked + decompiled (run `run-directory-listener-docs.sh`-style flow or per-module equivalent).
2. Read the decompiled primary class + base class + closely related helpers end-to-end.
3. Write the deep Markdown to the standard above (do **not** stop at catalog tables).
4. Build the PDF with Pandoc/xelatex into the correct `Documents/...` folder.
5. Keep prior versioned PDFs; use `-<VERSION>` suffix.

## Directory Listener reference implementation

- Deep doc: `../Documents/Listeners/26R1.11/PilotFish-Directory-Listener-Reference-26R1.11.md`
- Runner: `./scripts/run-directory-listener-docs.sh VERSION` (catalog + deep dive maintenance)
- Thin catalog JSON remains an input artifact under `index/eip-VERSION/`.
- Library layout: see `../Documents/README.md`.
