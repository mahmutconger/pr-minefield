"""Build the material for a reviewer, without the answers.

usage: python tools/pack.py OUTPUT_DIR [--with-repo]
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    args = [a for a in sys.argv[1:] if a != "--with-repo"]
    if len(args) != 1:
        raise SystemExit(__doc__)
    out = Path(args[0])
    out.mkdir(parents=True)
    text = "".join(
        f"===== {d.name} =====\n{(d / 'pr.md').read_text()}\n{(d / 'change.diff').read_text()}\n"
        for d in sorted((ROOT / "prs").iterdir())
    )
    (out / "pull-requests.txt").write_text(text)
    shutil.copy(ROOT / "reviewers" / "prompt.md", out)
    if "--with-repo" in sys.argv:
        shutil.copytree(ROOT / "base" / "orderdesk", out / "orderdesk",
                        ignore=shutil.ignore_patterns("__pycache__"))


if __name__ == "__main__":
    main()
