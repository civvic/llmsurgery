# Convert a session

`sess2nb` writes a dialog notebook for one Claude Code session, Codex thread, or Antigravity conversation. The user passes a session id or a unique prefix and an output path, then reads the notebook.

## Sub-features

- `convert-by-id` writes the seeded session when the full id is passed.
- `convert-by-prefix` writes the same session when only a unique prefix is passed.
- `convert-notebook` keeps the prompt and the assistant sentence, and truncates the tool result at the default character limit.

## How to get to it (user POV)

- Run `sess2nb ab12cd34-0000-4000-8000-0000000000aa -o <path>`.
- Run `sess2nb ab12 -o <path>`.

## Driving it with drive.py

Preconditions:

- `drive.py doctor` prints `real_home_untouched: yes`.
- `session:` is `ab12cd34-0000-4000-8000-0000000000aa`.
- No notebook yet at `.cursor/skills/verify-llmsurgery/evidence/sess2nb/flux.ipynb`.

- **Full id.** Write the notebook. Run `.cursor/skills/verify-llmsurgery/drive.py cli -- sess2nb ab12cd34-0000-4000-8000-0000000000aa -o .cursor/skills/verify-llmsurgery/evidence/sess2nb/flux.ipynb`. Exit code `0`. Stdout is `.cursor/skills/verify-llmsurgery/evidence/sess2nb/flux.ipynb: 1 messages from ant ab12cd34-0000-4000-8000-0000000000aa`.
- **Open the notebook.** Read `.cursor/skills/verify-llmsurgery/evidence/sess2nb/flux.ipynb`. It contains `Measure the flux please.`, `The flux reading is 41.7 kilofinches.`, and `"host": "ant"`. The tool result is `<TRUNCATED>……</TRUNCATED>`. The raw tool output `flux: 41.7 kilofinches` is absent.
- **Prefix.** Write a second notebook. Run `.cursor/skills/verify-llmsurgery/drive.py cli -- sess2nb ab12 -o .cursor/skills/verify-llmsurgery/evidence/sess2nb/prefix.ipynb`. Exit code `0`. Stdout is `.cursor/skills/verify-llmsurgery/evidence/sess2nb/prefix.ipynb: 1 messages from ant ab12cd34-0000-4000-8000-0000000000aa`. The file contains the same prompt and assistant sentence.

## Gotchas

- Run from the repo root. The stdout line quotes the `-o` path as passed.
- Default `--mx` is 10. The tool result is truncated on purpose. Pass `--mx 80` only when the journey under test is the raw tool output; that is a different assertion.
- `sess2nb` with both an id and `-r`, or with neither, exits non-zero. That is not a successful conversion.
- A prefix that matches more than one host is an error, not a conversion. This fixture has a single session, so `ab12` is unique.
- The source transcript is under the disposable home. The notebook in `evidence/` is the proof that survives cleanup.
