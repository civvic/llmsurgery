# Convert the newest session

`sess2nb -r` writes a dialog notebook for the newest transcript in the current project directory. The user does not pass a session id.

## Sub-features

- `recent-project` converts the seeded transcript when the working directory is the seeded project.
- `recent-notebook` shows the same prompt and assistant sentence as conversion by id.

## How to get to it (user POV)

- From the project directory that owns the session, run `sess2nb -r -o <path>`.

## Driving it with drive.py

Preconditions:

- `drive.py doctor` prints `real_home_untouched: yes`.
- `project:` is the seeded project directory.
- No notebook yet at `.cursor/skills/verify-llmsurgery/evidence/convert-newest/recent.ipynb`.

- **Newest in the project.** Use the doctor `project:` path as `--cwd`. Run `.cursor/skills/verify-llmsurgery/drive.py cli --cwd <project> -- sess2nb -r -o .cursor/skills/verify-llmsurgery/evidence/convert-newest/recent.ipynb`, substituting that path. Exit code `0`. Stdout is `.cursor/skills/verify-llmsurgery/evidence/convert-newest/recent.ipynb: 1 messages from ant ab12cd34-0000-4000-8000-0000000000aa`.
- **Open the notebook.** Read `.cursor/skills/verify-llmsurgery/evidence/convert-newest/recent.ipynb`. It contains `Measure the flux please.` and `The flux reading is 41.7 kilofinches.`

## Gotchas

- `--cwd` has to be the seeded project. The repo root has no transcript, and `sess2nb -r` then fails with `FileNotFoundError`.
- Do not pass a session id together with `-r`.
- The id in the stdout line is the transcript stem, not the text `-r`.
