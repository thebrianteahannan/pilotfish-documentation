# WAR -> Documentation pipeline

Generate PilotFish module docs from a shipped `eip.war.hs.*` file.

**Quality bar:** read [`DEEP_DIVE_STANDARD.md`](DEEP_DIVE_STANDARD.md). Catalog tables alone are not enough.

## Quick start (Directory Listener deep dive)

```bash
cd "war-pipeline"
./scripts/run-directory-listener-docs.sh 26R1.11
```

Requires an existing deep-dive Markdown:

`../PilotFish-Directory-Listener-Reference-<VERSION>.md`

(authored to the deep-dive standard from decompiled sources). The runner extracts the catalog, then builds the PDF from that deep Markdown.

Outputs:

- `../PilotFish-Directory-Listener-Reference-<VERSION>.pdf` -- **customer-facing deep dive**
- `index/eip-<VERSION>/directory-listener-catalog.json` -- machine catalog
- `docs/eip-<VERSION>/PilotFish-Directory-Listener-CatalogSummary-*.md` -- thin tables only

Does **not** overwrite `../PilotFish-Directory-Listener-Reference.pdf` (Git-era comparison doc).

WARs live in `../PilotFish WARs/` (e.g. `eip.war.hs.26R1.11`).

## Documenting more listeners / processors / transports

1. `./scripts/discover-eip-modules.sh VERSION` -- list module classes.
2. Extend `02-select-jars.sh` (or copy the JAR that contains the class).
3. Decompile (`03`).
4. Extract a catalog (clone `04-extract-directory-listener-catalog.py` pattern).
5. **Author a deep-dive Markdown** per `DEEP_DIVE_STANDARD.md` (Cursor agent expected).
6. Pandoc to `PilotFish-<Module>-Reference-<VERSION>.pdf`.

## Stages

| Script | Role |
|--------|------|
| `01-unpack-war.sh` | Unzip WAR |
| `02-select-jars.sh` | Copy PilotFish JARs for Directory Listener (+ core) |
| `03-decompile.sh` | CFR decompile |
| `04-extract-directory-listener-catalog.py` | JSON option/attribute catalog |
| `05-render-directory-listener-md.py` | Thin catalog summary only |
| `run-directory-listener-docs.sh` | Full DL flow + **deep-dive PDF** |
| `discover-eip-modules.sh` | List Listener/Processor/Transport classes |

## Notes

- First CFR download goes to `tools/cfr.jar`.
- Decompiled trees and exploded WARs are local build artifacts (see `.gitignore`).
- Optional UI screenshots: freeform capture into `../screenshots/inbox/`, then embed in the deep dive.
