---
name: verify-compact-budget
description: "Check that llmsurgery.compact.trunctoks_mid stays within its token budget for generated strings. Use when changing compaction rendering, token truncation, or trunctoks_mid, compact_text, bash_call, or generic_call in llmsurgery/compact.py."
---

# Compaction token budget

`trunctoks_mid` in `llmsurgery/compact.py` is the truncation step behind the compaction renderers. A result longer than `max_toks` is written into a compaction document, so the resumed host session can exceed the token budget the compaction was supposed to enforce.

The property: for the strings and budgets in the check, the text `trunctoks_mid` returns contains at most `max_toks` tokens under tiktoken `o200k_base`, a budget of zero or less returns `''`, and a string that already fits is returned unchanged.

## When a change touches this

The covered code is `trunctoks_mid`, `len_toks`, and `enc_toks` in `llmsurgery/compact.py`. The edit surface for that module is `ship/02_compact.ipynb`. `compact_text`, `bash_call`, and `generic_call` return `trunctoks_mid` unchanged, so a change to those functions also needs this check.

Last confirmed that this description matches the code: commit `b8807be8323971ef803574b560d28d6529672093`. Move that commit forward only after reading the function at the new commit and confirming the check still describes it.

## Run

From `/Users/vic/dev/repo/ext/llmsurgery`:

```sh
/Users/vic/dev/repo/.venv/bin/python .cursor/skills/verify-compact-budget/check_budget.py
```

The interpreter is the editable install of this checkout. The check needs `hypothesis==6.170.34` and `tiktoken==0.14.0` in that environment. Exit `0` prints `budget holds: trunctoks_mid stays within max_toks o200k_base tokens`. Any other exit is a failure. The assertion names the input string, the budget, and the token count of the result. That is the counterexample, in the function's own arguments.

The run is 200 generated examples, derandomized, strings up to 120 characters, and budgets from 0 through 64. It calls the real function and the real encoder. It does not model the encoder by hand.

## A failure the check must be able to see

This pass does not prove the check can fail. To see it fail, edit `trunctoks_mid` so that a positive budget returns `s` unchanged: immediately after `if max_toks <= 0: return ''`, add `return s`. Run the command again. It must exit non-zero and name a string whose token count is greater than the budget. On commit `b8807be8323971ef803574b560d28d6529672093` that broken function failed as `trunctoks_mid('0000', 1)` returning `0000`, which is 2 tokens. Restore `llmsurgery/compact.py` afterward. Do not leave the broken function in the tree, and do not change the check to accept it.

A failure of the unmodified code is a finding. Report the string, the budget, and the token count. Do not raise the budget or drop the assertion to make the check pass.

## Scope

The check covers the generated examples above, not every string and not every budget. It does not cover `fenced_code` (that function loops and can raise `ValueError` when the fence itself does not fit), `compact_messages`, the bytes written into a host transcript, or a later tiktoken encoding. A pass is a pass of this bounded check of `trunctoks_mid`, not of compaction as a whole.

`fenced_code` is the nearest second target: it promises the same budget by a different path, including the case where the budget is too small for a fence.
