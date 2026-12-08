# Sync the session mirror

`sess-index` rebuilds dialog notebooks for transcripts whose mirrored copy is missing or older, and leaves an unchanged copy in place. The user reads the counts it prints and the notebook under the mirror root.

## Sub-features

- `index-rebuild` writes the seeded session on a first sync.
- `index-fresh` reports that same notebook as fresh on the next sync.
- `index-notebook` keeps the prompt and the assistant sentence in the mirror.

## How to get to it (user POV)

- Run `sess-index`.
- Run `sess-index` again after nothing has changed.
- Run `sess-index --force` to rebuild even when the mtime matches. That entry is a separate assertion from the two above.

## Driving it with drive.py

Preconditions:

- `drive.py doctor` prints `real_home_untouched: yes`.
- `mirror:` is under `root:`.
- The mirror has not yet been built for this instance. A previous `sess-index` in the same instance makes the first command take the fresh path instead. Launch a new instance when the first-run count is the thing under test.

- **First sync.** Run `.cursor/skills/verify-llmsurgery/drive.py cli -- sess-index`. Exit code `0`. Stdout is `1 rebuilt, 0 fresh, 0 failed`.
- **Open the mirror.** The notebook is under the doctor `mirror:` path at `ant/<encoded-project>/ab12cd34-0000-4000-8000-0000000000aa.ipynb`. It contains `Measure the flux please.` and `The flux reading is 41.7 kilofinches.` Copy that file to `.cursor/skills/verify-llmsurgery/evidence/sync-mirror/flux.ipynb` before cleanup.
- **Unchanged sync.** Run `.cursor/skills/verify-llmsurgery/drive.py cli -- sess-index` again. Exit code `0`. Stdout is `0 rebuilt, 1 fresh, 0 failed`.

## Gotchas

- The mirror lives inside the disposable home. Cleanup deletes it. The copy under `evidence/sync-mirror/` is the proof.
- A second sync is fresh only when the source mtime still matches the notebook. `--force` rebuilds anyway and is not evidence for the fresh path.
- An empty Codex store and an empty Antigravity store contribute no rows. The rebuilt count is 1 because the fixture has one Claude transcript.
- This command does not remove a mirror notebook whose source transcript disappeared.
