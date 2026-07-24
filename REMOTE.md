# Running this project remotely (Cursor Cloud Agents)

Repo: https://github.com/thebrianteahannan/pilotfish-documentation

## Requirements

1. Paid Cursor plan with [Cloud Agents](https://cursor.com/docs/cloud-agent) enabled
2. GitHub connected in Cursor settings
3. A Cloud Agent [environment](https://cursor.com/dashboard/cloud-agents#environments) pointed at this repo

## What is in git vs local-only

| In git | Local / attach separately |
|--------|---------------------------|
| `Documents/` (Markdown + PDFs) | `PilotFish WARs/` (~1.5 GB) |
| `war-pipeline/scripts/`, standards, index | `war-pipeline/extract/`, `jars/`, `decompiled/` |
| `.cursor/rules/` | `war-pipeline/tools/cfr.jar` |
| Tracker + inventory JSON | eiConsole screenshot capture |

Cloud agents start from the **pushed** branch. Commit before **Move to Cloud**.

## Suggested Cloud Agent tools

Install in the environment (Dockerfile or setup snapshot):

- `pandoc` + a LaTeX engine (`xelatex` / TeX Live) for PDF generation
- JDK if you will decompile WARs remotely
- Download [CFR](https://www.benf.org/other/cfr/) into `war-pipeline/tools/cfr.jar` during setup if needed

## Typical remote workflow

1. Push docs/process changes from laptop
2. Start a Cloud Agent on this repo
3. Ask it to write the next module deep-dive under `Documents/{Listeners|Processors|Transports}/<version>/`
4. Review the PR / branch the agent pushes

For WAR decompile work, either keep that local or stage a slim decompiled tree into the repo when needed (do not commit full WAR extract).
