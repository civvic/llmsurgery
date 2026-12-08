# llmsurgery verification map

This directory is the maintained source for verifying the user-facing behavior of `sess2nb` and `sess-index`. Read the index before driving the app, then use the matching feature file as the recipe.

## Baseline preconditions

- The checkout is `/Users/vic/dev/repo/ext/llmsurgery` and commands run from that directory.
- The interpreter is `/Users/vic/dev/repo/.venv/bin/python`, via the `drive.py` shebang.
- `drive.py launch` has printed `llmsurgery-verify ready`.
- `drive.py doctor` reports `real_home_untouched: yes` and a session id `ab12cd34-0000-4000-8000-0000000000aa`.
- The seeded project is the `project:` path from doctor.
- Do not run the `sess2nb` or `sess-index` console scripts. They read the real home.
- Do not drive a second instance while `run/root` points at a live directory.

## Driving conventions

- Start every recipe from the baseline state unless its preconditions say otherwise.
- Treat every command as literal. Keep the session id, flags, and prompt text unchanged.
- Run commands through `.cursor/skills/verify-llmsurgery/drive.py cli`.
- Leave files under `evidence/` in place during cleanup.

## Proof and skip reporting

- Capture the command, stdout, stderr, exit code, and the notebook that was written.
- Open the notebook. Require the prompt and the assistant sentence, not only the CLI status line.
- Record the feature id and the entry point with every artifact.
- Report an unreachable path with the attempted command and the unmet precondition.
- Do not report a skipped entry point as verified through a different path.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph describing the user-visible behavior. It then uses exactly four H2 sections in this order.

1. `Sub-features` lists short IDs with one line for each behavior.
2. `How to get to it (user POV)` lists every user entry point.
3. `Driving it with drive.py` starts with `Preconditions:` and uses labeled bullets that pair each user action with an exact command and observable result.
4. `Gotchas` lists traps that can waste or invalidate a verification run.

## Features

- [Convert a session](./convert-session.md) covers `sess2nb` by full id and by unique prefix, including the written notebook.
- [Convert the newest session](./convert-newest.md) covers `sess2nb -r` for the seeded project directory.
- [Sync the session mirror](./sync-mirror.md) covers a first `sess-index` rebuild and a second unchanged run.
