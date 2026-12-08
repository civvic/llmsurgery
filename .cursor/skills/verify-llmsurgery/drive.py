#!/Users/vic/dev/repo/.venv/bin/python
"""Drive llmsurgery's CLIs against a disposable home.

`sess2nb` and `sess-index` locate transcripts through `Path.home()`, which
does not follow the HOME environment variable. This process patches
`Path.home` to a disposable root before importing llmsurgery. It refuses
`claudecompact`, `codexcompact`, and `agycompact` because those commands
replace the process with the host CLI.
"""
import argparse, os, shutil, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
RUN_FILE = Path(__file__).resolve().parent/'run'/'root'
REAL_HOME = Path.home()
SID = 'ab12cd34-0000-4000-8000-0000000000aa'
PROMPT = 'Measure the flux please.'
ANSWER = 'The flux reading is 41.7 kilofinches.'
REFUSED = ('claudecompact', 'codexcompact', 'agycompact')
_BANNED = (REAL_HOME/'.claude', REAL_HOME/'.codex', REAL_HOME/'.gemini')

def _root_from_disk():
    if not RUN_FILE.is_file(): return None
    text = RUN_FILE.read_text().strip()
    return Path(text) if text else None

def _refuse_root(root: Path):
    root = root.resolve()
    if root == REAL_HOME.resolve():
        raise SystemExit(f'refusing to drive the real home {root}')
    for banned in _BANNED:
        if root == banned or banned in root.parents or root in banned.parents:
            raise SystemExit(f'refusing root inside {banned}')
    return root

def isolate(root: Path):
    "Point Path.home and XDG dirs at `root` before llmsurgery is imported."
    root = _refuse_root(root)
    os.environ['HOME'] = str(root)
    os.environ['XDG_STATE_HOME'] = str(root/'state')
    os.environ['XDG_CONFIG_HOME'] = str(root/'config')
    os.environ['XDG_CACHE_HOME'] = str(root/'cache')
    for key in ('CLAUDE_CODE_SESSION_ID', 'CODEX_THREAD_ID', 'ANTIGRAVITY_CONVERSATION_ID'):
        os.environ.pop(key, None)
    Path.home = classmethod(lambda cls, pinned=root: pinned)
    return root

def _need_root():
    root = _root_from_disk()
    if root is None or not root.is_dir():
        raise SystemExit('no verification instance; run: drive.py launch')
    return isolate(root)

def project_dir(root: Path): return root/'project'

def seed(root: Path):
    proj = project_dir(root)
    proj.mkdir(parents=True, exist_ok=True)
    for name in ('state', 'config', 'cache'): (root/name).mkdir(exist_ok=True)
    from fastclaude.session import save_sess, tool_turn
    save_sess(tool_turn(PROMPT, 'flux_meter', {}, 'flux: 41.7 kilofinches', ANSWER, cwd=proj),
              sid=SID, cwd=proj)

def launch():
    if RUN_FILE.is_file() and _root_from_disk() and _root_from_disk().is_dir():
        raise SystemExit(f'instance already recorded at {RUN_FILE.read_text().strip()}; run drive.py cleanup first')
    root = Path(tempfile.mkdtemp(prefix='llmsurgery-verify-'))
    isolate(root)
    seed(root)
    RUN_FILE.parent.mkdir(parents=True, exist_ok=True)
    RUN_FILE.write_text(str(root)+'\n')
    print('llmsurgery-verify ready')

def doctor():
    root = _need_root()
    import llmsurgery
    from fastclaude.session import SESSIONS, sess_file
    from llmsurgery.oai import CODEX_HOME
    from llmsurgery.mirror import MIRROR
    pkg = Path(llmsurgery.__file__).resolve()
    if REPO not in pkg.parents:
        raise SystemExit(f'llmsurgery imported from {pkg}, not {REPO}')
    transcript = sess_file(SID, project_dir(root))
    if not transcript.is_file():
        raise SystemExit(f'missing seeded transcript {transcript}')
    if SESSIONS == REAL_HOME/'.claude'/'projects':
        raise SystemExit('session store is the real home')
    if not str(SESSIONS).startswith(str(root)):
        raise SystemExit(f'session store {SESSIONS} is outside {root}')
    print(f'root: {root}')
    print(f'package: {pkg}')
    print(f'version: {llmsurgery.__version__}')
    print(f'sessions: {SESSIONS}')
    print(f'session: {SID}')
    print(f'transcript: {transcript}')
    print(f'project: {project_dir(root)}')
    print(f'codex_home: {CODEX_HOME}')
    print(f'mirror: {MIRROR}')
    print('real_home_untouched: yes')

def cli(cwd, argv):
    if not argv: raise SystemExit('usage: drive.py cli [--cwd DIR] -- <sess2nb|sess-index> [args]')
    cmd, *args = argv
    if cmd in REFUSED:
        raise SystemExit(f'refusing {cmd}: it replaces this process with the host CLI')
    root = _need_root()
    if cwd is None: cwd = REPO
    os.chdir(cwd)
    sys.argv = [cmd, *args]
    from fastcore.script import _run_cli
    if cmd == 'sess2nb':
        from llmsurgery.sess import sess2nb
        _run_cli(sess2nb.__wrapped__, False, ['ref'])
        return
    if cmd == 'sess-index':
        from llmsurgery.mirror import sess_index
        _run_cli(sess_index.__wrapped__, False, None)
        return
    raise SystemExit(f'unknown command {cmd}; expected sess2nb or sess-index')

def cleanup():
    root = _root_from_disk()
    if root is None:
        print('llmsurgery-verify cleaned')
        return
    root = root.resolve()
    if not root.name.startswith('llmsurgery-verify-'):
        raise SystemExit(f'refusing to delete {root}: name is not llmsurgery-verify-*')
    if root == REAL_HOME.resolve() or REAL_HOME.resolve() in root.parents:
        raise SystemExit(f'refusing to delete {root}')
    if root.is_dir(): shutil.rmtree(root)
    RUN_FILE.unlink(missing_ok=True)
    print('llmsurgery-verify cleaned')

def main():
    p = argparse.ArgumentParser(prog='drive.py')
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('launch')
    sub.add_parser('doctor')
    sub.add_parser('cleanup')
    c = sub.add_parser('cli')
    c.add_argument('--cwd', type=Path)
    c.add_argument('argv', nargs=argparse.REMAINDER)
    ns = p.parse_args()
    if ns.cmd == 'launch': launch()
    elif ns.cmd == 'doctor': doctor()
    elif ns.cmd == 'cleanup': cleanup()
    else:
        argv = ns.argv
        if argv and argv[0] == '--': argv = argv[1:]
        cli(ns.cwd, argv)

if __name__ == '__main__': main()
