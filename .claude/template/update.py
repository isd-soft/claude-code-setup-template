"""Bring an existing copy of the template up to date. Run it in an up-to-date clone of the template.

  update.py <solution>                          report only, change nothing
  update.py <solution> --diff                   also show how the team's files differ
  update.py <solution> --write                  replace files the team never changed, add new files
  update.py <solution> --write --backup <dir>   the same for a solution that is not a clean git repository

A file counts as never changed when it is equal to any earlier version of the template.
"""
import argparse
import difflib
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[2]
VERSION = ".claude/template/VERSION"
FIRST = "5a8c557"  # the template before it had versions
OWN = {"CLAUDE.md", "README.md", ".serena/project.yml"}


def git(folder, *args, check=True):
    result = subprocess.run(["git", "-C", str(folder), *args], capture_output=True)
    if check and result.returncode:
        sys.exit(f"STOP git {args[0]} failed in {folder}: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout if result.returncode == 0 else None


def plain(data):
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def history(name):
    commits = git(TEMPLATE, "log", "--format=%H", "HEAD", "--", name).decode().split()
    return [plain(data) for data in (git(TEMPLATE, "show", f"{c}:{name}", check=False) for c in commits) if data is not None]


def base_files(version):
    """Files of the template version that the solution was copied from."""
    base = None if version else FIRST
    if version:
        commits = git(TEMPLATE, "log", "--format=%H", "HEAD", "--", VERSION).decode().split()
        same = [c for c in commits if (git(TEMPLATE, "show", f"{c}:{VERSION}", check=False) or b"").decode().strip() == version]
        base = same[0] if same else None
    return set(git(TEMPLATE, "ls-tree", "-r", "--name-only", base).decode().splitlines()) if base else set()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("solution", type=Path)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--diff", action="store_true")
    parser.add_argument("--backup", type=Path)
    args = parser.parse_args()
    solution = args.solution.resolve()
    if solution == TEMPLATE or not (solution / ".claude").is_dir():
        sys.exit("STOP give the root folder of a solution that was made from this template")
    if git(TEMPLATE, "status", "--porcelain").strip():
        sys.exit("STOP the clone of the template has uncommitted changes")
    if args.write and not args.backup:
        status = git(solution, "status", "--porcelain", check=False) if (solution / ".git").exists() else None
        if status is None or status.strip():
            sys.exit("STOP the solution is not a clean git repository. Commit first, or give --backup <folder>")

    marker = solution / VERSION
    old = marker.read_text(encoding="utf-8").strip() if marker.is_file() else ""
    new = git(TEMPLATE, "show", f"HEAD:{VERSION}").decode().strip()
    print(f"Template {old or 'before 1.1.0'} -> {new}{'' if args.write else ' (report only)'}\n")
    known, by_hand = base_files(old), 0
    for name in git(TEMPLATE, "ls-files").decode().splitlines():
        target, wanted = solution / name, plain(git(TEMPLATE, "show", f"HEAD:{name}"))
        if name.endswith(".gitkeep") or target.is_file() and plain(target.read_bytes()) == wanted:
            continue
        if not target.is_file():
            if name in known:
                print(f"REMOVED  {name}: the team removed it, left out")
                continue
            print(f"NEW      {name}")
        elif name in OWN or plain(target.read_bytes()) not in history(name):
            by_hand += 1
            print(f"BY HAND  {name}: changed by the team, left as it is")
            if args.diff and b"\0" not in wanted:
                texts = [d.decode("utf-8", "replace").splitlines() for d in (plain(target.read_bytes()), wanted)]
                print("\n".join(difflib.unified_diff(*texts, "solution", "template", lineterm="", n=1)) + "\n")
            continue
        else:
            print(f"UPDATE   {name}")
        if args.write:
            if target.is_file() and args.backup:
                saved = args.backup / name
                if saved.exists():
                    sys.exit(f"STOP {saved} exists. Give an empty backup folder")
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, saved)
            windows = b"\0" not in wanted and target.is_file() and b"\r\n" in target.read_bytes()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(wanted.replace(b"\n", b"\r\n") if windows else wanted)
    if by_hand:
        print(f"\n{by_hand} files differ and need a look by hand. See them with --diff, and read .claude/template/CHANGELOG.md.")


if __name__ == "__main__":
    main()
