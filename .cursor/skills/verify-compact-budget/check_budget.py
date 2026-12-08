"""Check that trunctoks_mid stays inside its token budget.

Run from the repo root:

    /Users/vic/dev/repo/.venv/bin/python .cursor/skills/verify-compact-budget/check_budget.py
"""
from hypothesis import given, settings, strategies as st
from llmsurgery.compact import len_toks, trunctoks_mid

@given(st.text(max_size=120), st.integers(min_value=0, max_value=64))
@settings(max_examples=200, derandomize=True, deadline=None, database=None)
def budget(text, max_toks):
    out = trunctoks_mid(text, max_toks)
    if max_toks <= 0:
        if out != '':
            raise AssertionError(f'budget {max_toks} returned {out!r} instead of an empty string')
        return
    got = len_toks(out)
    if got > max_toks:
        raise AssertionError(
            f'trunctoks_mid({text!r}, {max_toks}) is {got} tokens, over the budget of {max_toks}: {out!r}')
    if len_toks(text) <= max_toks and out != text:
        raise AssertionError(
            f'trunctoks_mid({text!r}, {max_toks}) changed a string that already fit: {out!r}')

if __name__ == '__main__':
    budget()
    print('budget holds: trunctoks_mid stays within max_toks o200k_base tokens')
