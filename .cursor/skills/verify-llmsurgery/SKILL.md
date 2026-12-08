---
name: verify-llmsurgery
description: "Drive llmsurgery's sess2nb and sess-index CLIs against a disposable home and capture the notebooks they write. Use when changing session lookup, dialog conversion, or the session mirror, or when a change must be proved against the real commands rather than a unit test."
---

# Verify llmsurgery

`llmsurgery` is a library and a set of CLIs. The user-facing commands are `sess2nb`, `sess-index`, `claudecompact`, `codexcompact`, and `agycompact`. This skill drives the first two. A user reads a Claude Code, Codex, or Antigravity transcript as a dialog notebook, or mirrors every local transcript into `$XDG_STATE_HOME/llmsurgery/mirror`.

The compact commands are real user commands and this skill does not drive them. Each one writes a compaction and then replaces the process with `claude`, `codex`, or `agy`. The driver exits before that handoff.

There is one recorded instance. `drive.py launch` refuses to create another while `run/root` points at a live directory. Do not run a second `cli` against that same root at the same time: `sess-index` writes the mirror in place.

## Launch

From the repo root `/Users/vic/dev/repo/ext/llmsurgery`, with `/Users/vic/dev/repo/.venv/bin/python` (the editable install of this checkout):

```sh
.cursor/skills/verify-llmsurgery/drive.py launch
```

Ready is the line `llmsurgery-verify ready`. The process creates a directory named `llmsurgery-verify-*` under the system temp dir, patches `Path.home` to that directory, and writes one Claude Code transcript there before importing llmsurgery. The seeded project is `$ROOT/project`. The seeded session id is `ab12cd34-0000-4000-8000-0000000000aa`. The user text is `Measure the flux please.` The assistant text is `The flux reading is 41.7 kilofinches.` Codex and Antigravity stores under that home stay empty.

`Path.home()` does not follow `HOME`. A normal shell's `sess2nb` or `sess-index` reads the real `~/.claude`, `~/.codex`, and `~/.gemini` stores. Do not invoke those console scripts for verification.

Tear down with Cleanup. Launch is not a long-running server.

## Doctor

Run this before driving, and again whenever a command looks wrong:

```sh
.cursor/skills/verify-llmsurgery/drive.py doctor
```

It is read-only. Require every line below, with the same absolute root on each path:

- `root:` is the directory recorded in `.cursor/skills/verify-llmsurgery/run/root`
- `package:` is `/Users/vic/dev/repo/ext/llmsurgery/llmsurgery/__init__.py`
- `version:` is the installed package version (`0.0.22` at the time this skill was generated)
- `sessions:`, `transcript:`, `project:`, `codex_home:`, and `mirror:` are all under `root:`
- `session:` is `ab12cd34-0000-4000-8000-0000000000aa`
- `real_home_untouched: yes`

Exit status is non-zero when no instance is recorded, the package is not this checkout, or a store path is the real home. Do not drive that instance.

## Drive

The harness is `.cursor/skills/verify-llmsurgery/drive.py`. Run it from the repo root.

```sh
.cursor/skills/verify-llmsurgery/drive.py cli -- <command> [args]
.cursor/skills/verify-llmsurgery/drive.py cli --cwd <project> -- <command> [args]
```

`<command>` is `sess2nb` or `sess-index`. The text after `--` is the real CLI's argv, including `-h`.

`sess2nb` writes one dialog notebook. Pass exactly one of a session id (or a unique prefix) and `-r`. `-o` sets the notebook path and adds `.ipynb` when missing. `--mx` defaults to 10 and truncates rendered tool strings. `-s` keeps only the post-compaction view. `-t` drops tool calls.

`sess2nb -r` selects the newest transcript for the process working directory. Pass `--cwd` as the `project:` path from doctor. Any other cwd makes the command miss the seeded session.

`sess-index` prints `N rebuilt, M fresh, K failed`. The mirror is the `mirror:` path from doctor. `--force` rebuilds every notebook. `--verbose` prints each rebuilt path.

`claudecompact`, `codexcompact`, and `agycompact` are refused. The driver exits with a message and does not exec the host.

Recipes for each feature are in `features/`. Read `features/README.md` first. A proof that uses one entry point does not cover an entry point the map lists separately.

## Evidence

Write proof under `.cursor/skills/verify-llmsurgery/evidence/<feature-id>/`. Cleanup never deletes that directory.

For each journey record the command, stdout, stderr, and exit code. Also keep the notebook the command wrote. A printed path is not enough: open the notebook and check the prompt `Measure the flux please.` and the assistant sentence `The flux reading is 41.7 kilofinches.` The default tool rendering is part of the proof: the tool result is `<TRUNCATED>……</TRUNCATED>`, not the raw tool output `flux: 41.7 kilofinches`.

`sess-index` writes inside the disposable root. Copy that notebook into `evidence/` before cleanup. The copy is the surviving proof; the file under the root is not.

Do not point the driver at a live Claude, Codex, or Antigravity store. Do not set a session-id environment variable to borrow the user's current conversation. The seeded transcript is the production format (`fastclaude` `save_sess`), not a test-only endpoint.

## Cleanup

```sh
.cursor/skills/verify-llmsurgery/drive.py cleanup
```

This deletes the disposable directory recorded in `run/root` and removes that pointer. It deletes a directory only when the name starts with `llmsurgery-verify-` and the path is not the real home. It does not delete `evidence/`. After cleanup, `drive.py doctor` must fail with `no verification instance`.

## Helpers

`.cursor/skills/verify-llmsurgery/drive.py` is executable. The commands in Launch, Doctor, Drive, and Cleanup are the full invocation. `launch` seeds the transcript. `doctor` prints the checks above. `cli` runs `sess2nb` or `sess-index` with `Path.home` pinned. `cleanup` removes the disposable home.
