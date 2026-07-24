---
title: "Freeform eiConsole Capture -- Browse, Auto-Capture, Map to Code"
author: "PilotFish Documentation"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---

# Purpose

You should be able to **open eiConsole, click around freely**, and have captures flow to Cursor automatically. Cursor then **reads the images**, matches what it sees to the **XCS source**, and updates documentation. You should **not** narrate every screenshot.

This replaces the old shot-list / "Ready for DL-02" protocol.

---

# Goal UX

```text
You: open eiConsole, click through Directory Listener tabs, change options
Mac: dumps PNGs into a watched inbox (hotkey and/or timed capture)
Cursor: sees new images -> reads UI labels -> greps code -> updates Markdown/PDF
You: keep browsing; optionally say "process what I just captured" or leave a watcher running
```

No per-shot IDs. No waiting for "Ready." Captures are chronological evidence; the agent does the alignment work.

---

# Folders

Already created under the docs workspace:

| Path | Role |
|------|------|
| `.../PilotFish Documentation/screenshots/inbox/` | New captures land here |
| `.../PilotFish Documentation/screenshots/processed/` | After the agent has used a capture, it can move it here |

Helper script:

`.../PilotFish Documentation/capture-eiconsole.sh`

---

# Two capture modes (use either or both)

## Mode 1 -- Your normal Mac screenshots (recommended default)

Point macOS Screenshot output at the inbox (one-time):

```bash
defaults write com.apple.screencapture location \
  "/Users/brianhannan/Documents/PilotFish Documentation/screenshots/inbox"
killall SystemUIServer
```

Then while browsing eiConsole:

| Shortcut | Effect |
|----------|--------|
| **Cmd-Shift-3** | Whole screen -> inbox |
| **Cmd-Shift-4** | Selection -> inbox |
| **Cmd-Shift-4, then Space, click window** | Single window -> inbox |
| **Cmd-Shift-5** | Screenshot toolbar (still / video) |

You click around and hit a shortcut whenever the UI looks useful. No chat message required per capture.

To restore the default Desktop location later:

```bash
defaults delete com.apple.screencapture location
killall SystemUIServer
```

## Mode 2 -- Hands-free timed capture while you browse

If even hotkeys feel like friction, run a timed capturer in a terminal:

```bash
cd "/Users/brianhannan/Documents/PilotFish Documentation"
chmod +x capture-eiconsole.sh
./capture-eiconsole.sh --watch 4
```

That writes `capture_YYYYMMDD_HHMMSS.png` into `screenshots/inbox/` every 4 seconds until Ctrl-C.

**Tips:**

- Put eiConsole on the display being captured; avoid covering it with Cursor.
- 3-5 seconds is a good interval for tab clicking; slower if you linger on each panel.
- Expect duplicates -- that is fine. The agent dedupes by content/tab.

---

# How Cursor uses the captures

When new PNGs appear (or when you say something like "I dumped a bunch of screenshots" / "process the inbox"):

1. **List** new files in `screenshots/inbox/`.
2. **Read each image** (Cursor can inspect PNGs visually).
3. **Extract UI structure:** tabs, field labels, tooltips if visible, enabled/disabled controls, sample values.
4. **Map to code** in `/Users/brianhannan/IdeaProjects/xcs` (e.g. `DirectoryListener.getConfigurationDescriptor()`, tags, defaults, dependencies).
5. **Update docs:** insert figures, correct option names, note nuances the UI makes obvious that code comments miss.
6. **Move** handled files to `screenshots/processed/` (or leave them if you prefer a full raw archive).
7. **Regenerate PDFs.**

You do not need to explain what each image is. Captions and mapping are the agent's job. Optional one-liner context helps only when the UI is ambiguous ("this is the throttling tab on a child listener").

---

# Agent loop (optional, for live sessions)

For a live documentation session, Cursor can watch the inbox on an interval (e.g. every 30-60s):

- If new PNGs exist -> process them -> short status ("saw Criteria tab; matched MinSecondsSinceFileModified default 10")
- If inbox empty -> stay quiet

You keep clicking. The agent keeps correlating. Stop the loop when the browsing session ends.

Chat cues that work well:

| You say | Agent does |
|---------|------------|
| "Start watching inbox" | Begin periodic inbox processing |
| "Process inbox" | One-shot drain of current captures |
| "Update Directory Listener doc from these" | Focus mapping on that PDF |
| "Stop watching" | End the loop |

You still should **not** say "take screenshot of X."

---

# What "good" browsing looks like

To maximize what the agent can learn from images alone:

1. Open a **real sample route** with the module configured.
2. Walk **every config tab** slowly enough that timed capture (or a hotkey) can catch each one.
3. Toggle options that **reveal dependent fields** (e.g. Postprocess = Move so Target Directory appears; Synchronous = true so timeout appears).
4. Prefer **filled sample values** over empty blanks when blanks hide behavior.
5. Avoid passwords / customer secrets on screen.
6. If a dialog or tooltip matters, leave it open for a beat (timed mode) or hit Cmd-Shift-4 (hotkey mode).

---

# Mapping quality bar

For each visible control, the agent should try to record:

| From image | From code |
|------------|-----------|
| Label text | Configuration item label |
| Tab name | `ConfigurationTab.*` |
| Default / sample value | Descriptor default |
| Shown/hidden dependency | `addDependingItems(...)` |
| Tooltip if readable | Descriptor tooltip string |
| Odd UI behavior | Runtime method nuances |

Discrepancies (UI label != code comment, missing docs option, wrong default) get fixed in the Markdown/PDF.

---

# Privacy

- Inbox may contain full-screen shots (menu bar, other apps). Prefer **window capture** (Cmd-Shift-4, Space) when practical.
- Timed full-display capture can include Cursor chat -- fine for local docs; scrub before external sharing.
- Delete or avoid capturing license keys, credentials, PHI.

---

# Anti-patterns (intentionally avoided)

| Avoid | Why |
|-------|-----|
| Shot IDs and "Ready for DL-02" | Slow, error-prone, unnecessary |
| Agent asking permission per capture | Breaks flow |
| You describing every field in chat | Images + code already have the truth |
| Perfect first-try automation of Swing clicks | Fragile; freeform browsing is cheaper |

---

# Quick start (5 minutes)

1. Point screenshots at the inbox (Mode 1) **or** start `./capture-eiconsole.sh --watch 4` (Mode 2).
2. Tell Cursor: **"Start watching inbox and update the Directory Listener doc from whatever I capture."**
3. Open eiConsole; click through the listener tabs and toggle dependent options.
4. When done browsing, say **"Process inbox and regenerate the PDF"** (if a watcher was not already doing it).
5. Review the updated PDF.

---

# Restore / cleanup

```bash
# Stop timed capturer
# Ctrl-C in that terminal

# Restore macOS default screenshot location
defaults delete com.apple.screencapture location
killall SystemUIServer

# Optional: clear processed archive
# rm -rf ".../screenshots/processed/"*
```

---

# Summary

**You browse. The Mac captures. Cursor reads images, matches code, writes docs.**

That is the intended workflow for illustrating PilotFish modules going forward.

---

*Process note -- July 2026. Replaces shot-list Option A protocol.*
