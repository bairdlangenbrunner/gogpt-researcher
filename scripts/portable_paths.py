"""
Git clean filter: the committed copy of a batch or scope file carries repo-relative paths, never
this machine's absolute ones (the repo is public, and an absolute path names the user's home
folder). The working tree keeps what the scripts wrote, because a running sweep needs absolute
paths (state-sweep.js hands brief_path and shard_path to agents as they are).

    python scripts/portable_paths.py < file > file      # what git runs on `git add`
    python scripts/portable_paths.py --install          # set the filter in .git/config (once per clone)
    git add --renormalize batches scopes                # rewrite files already committed

What it rewrites: the repo root followed by a slash becomes nothing ("<root>/batches/x" becomes
"batches/x"), the bare repo root becomes ".", and any other path in the home folder starts with
"~/". .gitattributes names the files it runs on (filter=portable). Without --install the attribute
is ignored and files commit as they are. Baird 2026-12-14.
"""
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def portable(text: str, root: str = str(REPO_ROOT), home: str = str(Path.home())) -> str:
    text = text.replace(root + "/", "").replace(root, ".")
    return text.replace(home.rstrip("/") + "/", "~/")


def main():
    if "--install" in sys.argv[1:]:
        subprocess.run(["git", "-C", str(REPO_ROOT), "config", "filter.portable.clean", "python3 scripts/portable_paths.py"], check=True)
        subprocess.run(["git", "-C", str(REPO_ROOT), "config", "filter.portable.required", "false"], check=True)
        print("filter.portable installed")
        return
    data = sys.stdin.buffer.read()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        sys.stdout.buffer.write(data)
        return
    sys.stdout.buffer.write(portable(text).encode("utf-8"))


if __name__ == "__main__":
    main()
