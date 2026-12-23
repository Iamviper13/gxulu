# Gxulu Village Website - Build Workflow

Condensed Script Plan Way. Read before writing code.

## Two rules that hold everything up
1. Scripts write files. Not the editor. Not the terminal.
2. The script verifies itself. Exit 0 only when green.

## Language routing
- Frontend (`.astro`, `.css`, `.js`): PowerShell - `scripts/ship-batch-web-NN-<name>.ps1`
- Config, content, docs, `.py`: Python - `scripts/ship_<name>.py`
- Mixed batch: split into `ship_web_NNa_*` (Python) and
  `ship-batch-web-NNb_*` (PowerShell)

## Batch order
00 discipline -> 01a config -> 01b scaffold -> 02 tokens -> 03 layout
-> 04 home -> 05 story -> 06 places -> 07 churches -> 08 people
-> 09 contact -> 10 verify -> 11 deploy -> 12 git init.

No batch N+1 until batch N exits 0.

## Backup rule
Every write() copies the existing file to `<name>.bak` first.
`.bak` files are the revert path during the build.

## Git rule
Repo is created now. Commit at the end (ship_git_init.py), not incrementally.

## Content markdown exception
Markdown in `src/content/` may be edited directly by the content editor.
Frontmatter is written by a helper script, never typed by hand.
All code, config, and templates: scripts only.

## What never happens
- Editing `.astro`, `.css`, `.js`, `.json` by hand
- Pasting code into the terminal after bootstrap
- Starting batch N+1 before batch N is green