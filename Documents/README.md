# PilotFish documentation library

Organized by module kind, then by source tree / WAR version.

```
Documents/
  General/
    XCS/          # Framework and cross-cutting docs from Git/XCS
    Process/      # How we document (WAR pipeline, screenshot workflows)
  Listeners/
    XCS/
    <WARVERSION>/ # e.g. 26R1.11
  Processors/
    XCS/
    <WARVERSION>/
  Transports/
    XCS/
    <WARVERSION>/
  Routing/
    <WARVERSION>/   # Conditional Node Router, etc.
```

New module PDFs should be written into the matching folder.

**Progress tracker:** [`General/Process/PilotFish-Module-Documentation-Tracker.pdf`](General/Process/PilotFish-Module-Documentation-Tracker.pdf) — full Listener / Processor / Transport inventory from 26R1.11 with a matrix of which versions already have deep-dive docs. Update it when you add a new module PDF.
