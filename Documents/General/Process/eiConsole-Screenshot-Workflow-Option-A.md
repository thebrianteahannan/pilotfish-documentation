---
title: "eiConsole Screenshot Collaboration Workflow (Option A)"
author: "PilotFish Documentation"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---

# Purpose

This document describes **Option A**: a lightweight collaboration workflow for adding real **eiConsole** screenshots to PilotFish documentation PDFs.

**Division of labor:**

| Role | Responsibility |
|------|----------------|
| **You** | Open eiConsole, navigate to the exact screens, arrange windows so they are readable |
| **Cursor agent** | Capture screenshots, crop/rename, insert into Markdown sources, regenerate PDFs |

This avoids brittle desktop UI automation while still producing accurate, version-specific UI illustrations.

---

# 1. Why Option A

eiConsole is a **desktop Java (Swing) application**, not a web page. Cursor's browser screenshot tools cannot drive it. Automated Accessibility scripting is possible but fragile across dialogs, licenses, and OS focus.

Option A is:

- Fast to start
- High screenshot quality (you control what is on screen)
- Easy to repeat for each new documentation topic
- Compatible with Mac-native eiConsole and/or a Parallels Windows VM (you navigate; agent captures)

---

# 2. Prerequisites

1. eiConsole installed and launchable (Mac: `/Applications/eiConsole/eiConsole.app`, or Windows via Parallels).
2. A working directory / sample route available that shows the feature being documented (e.g. a route with a Directory Listener).
3. Documentation workspace:  
   `/Users/brianhannan/Documents/PilotFish Documentation/`
4. Optional but recommended: a dedicated folder for raw captures:  
   `/Users/brianhannan/Documents/PilotFish Documentation/screenshots/`

---

# 3. End-to-end workflow

```text
1. Agree on a shot list (section 4)
2. You launch eiConsole and open the target route/module
3. You arrange the window (full config panel visible, no secrets)
4. You tell the agent: "Ready for shot DL-01" (or similar ID)
5. Agent captures the screen / focused window
6. Agent saves PNG under screenshots/ with the shot ID name
7. Repeat until the shot list is done
8. Agent embeds images in the Markdown doc and regenerates the PDF
9. You review the PDF; request retakes if needed
```

### Timing tip

Capture one shot at a time. Do not change the screen until the agent confirms the file was saved.

---

# 4. Shot list template

Use stable IDs so Markdown and filenames stay in sync.

**Naming convention:** `{DOC}-{NN}-{short-slug}.png`

Examples for Directory Listener docs:

| ID | Filename | What you open | Notes for capture |
|----|----------|---------------|-------------------|
| DL-01 | `DL-01-route-canvas.png` | Route with Directory Listener on the canvas | Whole route view; listener selected if possible |
| DL-02 | `DL-02-listener-basic.png` | Directory Listener config -- Basic / main tab | Polling interval, directory, name/extension restrictions visible |
| DL-03 | `DL-03-listener-criteria.png` | Criteria tab | Min seconds / min-max days |
| DL-04 | `DL-04-listener-sorting.png` | Sorting tab | Method + direction |
| DL-05 | `DL-05-listener-postprocess.png` | Post-process tab | Delete / Move / Keep + target directory |
| DL-06 | `DL-06-listener-advanced.png` | Advanced tab | Max tx/run, subfolders, sync, combine, hidden files |
| DL-07 | `DL-07-listener-scheduling.png` | Scheduling tab | Start/end, exclusions, timezone |
| DL-08 | `DL-08-listener-throttling.png` | Throttling tab (inherited) | Mode / mechanism if relevant |

For framework docs (threads / transactions), a separate list might include:

| ID | Example subject |
|----|-----------------|
| FW-01 | Route stage graph overview |
| FW-02 | Thread / pool configuration UI (if exposed) |
| FW-03 | Transaction attributes / testing panel |
| FW-04 | Tracing or transaction log viewer |

Keep each shot list in the doc's Markdown as a checklist so progress is visible.

---

# 5. Your checklist (before saying "Ready")

- [ ] eiConsole is the frontmost app (or the intended window is fully visible)
- [ ] Sensitive data is hidden (passwords, customer paths, license keys, real PHI/PII)
- [ ] Fonts/UI scale are readable (avoid tiny remote-desktop scaling if possible)
- [ ] Relevant fields are filled with **realistic sample** values (not empty if emptiness hides options)
- [ ] Dependent fields are expanded (e.g. Move selected so Target Directory is visible)
- [ ] No unrelated modal dialogs covering the panel
- [ ] You know the shot ID you are fulfilling

---

# 6. Agent checklist (on each "Ready")

1. Capture using macOS tools, preferring the **frontmost window** when possible.
2. Save to:  
   `.../PilotFish Documentation/screenshots/{ID}-{slug}.png`
3. Confirm path + dimensions back to you in chat.
4. Optionally open/verify the image is not blank/black.
5. Do **not** advance to the next shot until you navigate and say ready again.

### Capture commands the agent may use

**Frontmost window (preferred when it works):**

```bash
screencapture -l $(osascript -e 'tell app "System Events" to get id of first window of process "..."') ...
```

**Interactive / full screen fallbacks:**

```bash
# Entire main display
screencapture -x "/path/to/screenshots/DL-02-listener-basic.png"

# Interactive selection (requires you to drag a region)
screencapture -i "/path/to/screenshots/DL-02-listener-basic.png"
```

If Accessibility permissions block window-ID capture, fall back to full-display capture and crop, or ask you to run an interactive selection once.

---

# 7. Inserting screenshots into documentation

Markdown pattern (Pandoc-friendly):

```markdown
### Polling interval

![Directory Listener basic configuration (DL-02)](screenshots/DL-02-listener-basic.png)

*Figure DL-02. Directory Listener -- basic polling and file restriction options.*
```

Then regenerate:

```bash
cd "/Users/brianhannan/Documents/PilotFish Documentation"
pandoc "PilotFish-Directory-Listener-Reference.md" \
  -o "PilotFish-Directory-Listener-Reference.pdf" \
  --pdf-engine=xelatex \
  -V geometry:margin=1in
```

### PDF image sizing tips

- Prefer PNGs at native retina resolution; Pandoc/LaTeX will scale them.
- If images overflow page width, add explicit width in Markdown, e.g.:

```markdown
![...](screenshots/DL-02-listener-basic.png){ width=90% }
```

- Keep one primary figure per subsection; avoid dumping every tab into a single page.

---

# 8. Session protocol (chat script)

Use short, predictable messages:

**You:**

> Ready for DL-02. Directory Listener Basic tab is frontmost.

**Agent:**

> Captured `screenshots/DL-02-listener-basic.png` (1800x1200). Ready for next.

**You:**

> Ready for DL-03. Criteria tab.

**Agent:**

> Captured `screenshots/DL-03-listener-criteria.png`. ...

At the end:

**You:**

> All shots done -- insert into Directory Listener PDF and regenerate.

**Agent:** updates Markdown, regenerates PDF, reports paths.

---

# 9. Retakes and versioning

| Situation | Action |
|-----------|--------|
| Wrong tab / cropped fields | Keep same ID; overwrite PNG; regenerate PDF |
| Better sample values later | Overwrite PNG; no Markdown change if filename unchanged |
| UI differs by product version | Add version in caption, e.g. "eiConsole 24R1.80" |
| Parallel Mac vs Windows UI | Suffix filenames: `DL-02-mac.png` / `DL-02-win.png` if both needed |

Do not rename IDs casually once they are referenced in docs.

---

# 10. Privacy and safety

- Prefer **sample** working directories and fake hostnames.
- Scrub license dialogs and customer route names if docs will be shared externally.
- Do not capture password fields with real credentials filled in.
- If a shot accidentally includes secrets, delete the PNG and retake; regenerate PDF so the secret is not left in an old PDF copy.

---

# 11. Suggested first session (Directory Listener)

Approximate time: **15-25 minutes**.

1. Create `screenshots/` folder (agent can do this).
2. You open a route that has a Directory Listener.
3. Capture DL-01 through DL-07 (and DL-08 if throttling is in scope).
4. Agent embeds figures into `PilotFish-Directory-Listener-Reference.md`.
5. Regenerate `PilotFish-Directory-Listener-Reference.pdf`.
6. Quick review pass; retake any unclear shots.

---

# 12. Future options (if A becomes tedious)

If shot volume grows large:

| Option | When to consider |
|--------|------------------|
| **B -- scripted Mac UI** | Same shots every release for regression docs |
| **C -- Windows VM captures** | Docs must match Windows customer UI exactly |
| **Hybrid** | You navigate once; agent records a shot checklist + saved window layouts |

Option A remains the default until automation proves cheaper than human navigation.

---

# 13. Quick reference card

```text
YOU: open screen -> say "Ready for {ID}"
AGENT: screencapture -> screenshots/{ID}-*.png -> confirm
REPEAT
YOU: "Insert and regenerate"
AGENT: edit Markdown -> pandoc -> PDF path
```

---

*PilotFish documentation process note -- July 2026.*
