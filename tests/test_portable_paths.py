import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from portable_paths import portable  # noqa: E402


def test_repo_paths_become_relative_and_home_paths_start_with_tilde():
    root, home = "/home/u/code/repo", "/home/u"
    text = '{"repo": "/home/u/code/repo", "csv": "/home/u/code/repo/scripts/x.csv", "py": "/home/u/miniconda3/bin/python"}'
    assert portable(text, root, home) == '{"repo": ".", "csv": "scripts/x.csv", "py": "~/miniconda3/bin/python"}'


def test_text_without_paths_is_unchanged():
    assert portable("no paths here", "/home/u/code/repo", "/home/u") == "no paths here"
