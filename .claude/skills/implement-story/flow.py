"""Remember which parts of a story the developer approved, and notice when something changed since.

  flow.py status                                         all stories in work, and their next step
  flow.py status <story>                                 what is done, and the next step
  flow.py approve <story> story|plan --said "<words>"    record the developer's answer
  flow.py approve <story> code --said "<words>" [--repo src/api ...]
  flow.py ticket <story> --said "<words>" | --none       the story text was offered for the tracker
  flow.py pr <story> <url>                               remember a pull request, after each push to it
  flow.py done <story>                                   the story is merged and finished

<story> is the story file, or <Feature>/<NN>-<title>. State: ai/docs/flow/<Feature>/<NN>-<title>.json.
Story and plan are compared by content, code by a snapshot of each git repository.
"""
import argparse
import datetime
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "ai" / "docs"


def git(repo, *args, env=None):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", env=env)
    if result.returncode:
        sys.exit(f"STOP git {args[0]} failed in {repo}: {result.stderr.strip()}")
    return result.stdout.strip()


def story_key(text):
    path = Path(text)
    if path.suffix == ".md":
        path = (path if path.is_absolute() else ROOT / path).resolve()
        for kind in ("stories", "plans", "logs"):
            if path.is_relative_to(DOCS / kind):
                return path.relative_to(DOCS / kind).with_suffix("").as_posix()
        sys.exit(f"STOP {text} is not in ai/docs/stories, plans or logs")
    if path.is_absolute() or ".." in path.parts:
        sys.exit("STOP give the story file, or <Feature>/<NN>-<title>")
    return path.as_posix()


def files_of(key):
    paths = {part: DOCS / kind / f"{key}.md" for part, kind in (("story", "stories"), ("plan", "plans"), ("code", "logs"))}
    return {part: path if path.is_file() else None for part, path in paths.items()}


def content(path):
    # Line endings, trailing spaces, ticked boxes and the ticket line are not a change of content.
    lines = [line.rstrip() for line in path.read_text(encoding="utf-8").splitlines()]
    text = "\n".join(line for line in lines if not line.startswith("> Ticket:"))
    return re.sub(r"(?m)^(\s*[-*] )\[[xX]\]", r"\1[ ]", text.strip())


def content_hash(path):
    return hashlib.sha256(content(path).encode("utf-8")).hexdigest()


def show_change(part, entry, path):
    print(f"NOTE changed in the {part} since the approval:")
    print("\n".join(list(difflib.unified_diff(entry["text"].splitlines(), content(path).splitlines(), lineterm="", n=1))[2:]))


def repositories():
    """The solution itself, if it is a git repository, and each project in src/ with its own."""
    found = [ROOT] if (ROOT / ".git").exists() else []
    src = ROOT / "src"
    return found + (sorted(p for p in src.iterdir() if (p / ".git").exists()) if src.is_dir() else [])


def name_of(repo):
    return repo.relative_to(ROOT).as_posix()


def ignored(repo, path):
    return subprocess.run(["git", "-C", str(repo), "check-ignore", "-q", "--no-index", path], capture_output=True).returncode == 0


def snapshot(repo):
    """Tree id of the working copy. The real index stays untouched."""
    left_out = [p.relative_to(repo).as_posix() for p in (DOCS, *repositories()) if p != repo and p.is_relative_to(repo)]
    index = Path(git(repo, "rev-parse", "--absolute-git-dir")) / "index"
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "index"
        if index.is_file():
            shutil.copy2(index, copy)
        env = dict(os.environ, GIT_INDEX_FILE=str(copy))
        if left_out:
            git(repo, "rm", "-r", "-q", "--cached", "--ignore-unmatch", "--", *left_out, env=env)
        # git add refuses an exclude for a path that is ignored anyway.
        skip = [f":(exclude){path}" for path in left_out if not ignored(repo, path)]
        git(repo, "add", "-A", "--", ".", *skip, env=env)
        return git(repo, "write-tree", env=env)


def trees(entry):
    return {name: saved["tree"] for name, saved in entry["repos"].items()}


def changed_repos(entry):
    repos = {name_of(repo): repo for repo in repositories()}
    return [name for name, saved in entry["repos"].items() if name not in repos or snapshot(repos[name]) != saved["tree"]]


def log_state(log):
    if not log:
        return "missing"
    match = re.search(r"(?mi)^\W*Status:\W*(in progress|done)", log.read_text(encoding="utf-8"))
    return match.group(1).lower() if match else "done"


def evaluate(files, state):
    approved = state.get("approved", {})
    result = {"story": "missing", "plan": "missing", "code": log_state(files["code"])}
    for part, before in (("story", None), ("plan", "story")):
        entry = approved.get(part)
        if not files[part]:
            continue
        if not entry:
            result[part] = "waiting for review"
        elif before and (not files[before] or entry[before] != content_hash(files[before])):
            result[part] = f"the {before} changed since the approval"
        else:
            result[part] = "approved" if entry["hash"] == content_hash(files[part]) else "changed since the approval"
    if result["code"] == "done":
        entry = approved.get("code")
        if not entry:
            result["code"] = "waiting for review"
        elif not files["plan"] or entry["plan"] != content_hash(files["plan"]):
            result["code"] = "the plan changed since the approval"
        else:
            result["code"] = "changed since the approval" if changed_repos(entry) else "approved"

    if state.get("done"):
        step = "nothing, the story is finished"
    elif result["story"] != "approved":
        step = "write the story" if not files["story"] else "review the story"
    elif not state.get("ticket") and not approved.get("plan"):
        step = "offer the story for the tracker"
    elif result["plan"] != "approved":
        step = "write the plan" if not files["plan"] else "review the plan"
    elif result["code"] in ("missing", "in progress"):
        step = "write the code" if result["code"] == "missing" else "continue the code"
    elif result["code"] != "approved":
        step = "review the code"
    else:
        step = "follow the pull request" if state.get("published") == trees(approved["code"]) else "publish"
    return result, step


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def report(key, files, state):
    result, step = evaluate(files, state)
    approved = state.get("approved", {})
    for part in ("story", "plan", "code"):
        print(f"{part + ':':<8}{result[part]}" + (f"  ({files[part].relative_to(ROOT).as_posix()})" if files[part] else ""))
    branches = {name_of(repo): git(repo, "branch", "--show-current") for repo in repositories()}
    for name, branch in branches.items():
        print(f"branch: {branch or '(none)'}  in {name}")
    for part in ("story", "plan"):
        if part in approved and files[part] and approved[part]["hash"] != content_hash(files[part]):
            show_change(part, approved[part], files[part])
    if "code" in approved:
        for name, saved in approved["code"]["repos"].items():
            if branches.get(name) != saved["branch"]:
                print(f"NOTE the code in {name} was approved on branch {saved['branch']}. Switch to it before going on.")
        for name in changed_repos(approved["code"]):
            print(f"NOTE changed in {name} since the approval. See: git -C {name} diff {approved['code']['repos'][name]['tree']}")
    for url in state.get("prs", []):
        print(f"pr:     {url}")
    print(f"NEXT:   {step}")


def approve(args, files, state):
    part, now = args.part, datetime.datetime.now().isoformat(timespec="seconds")
    result, _ = evaluate(files, state)
    if not args.said.strip():
        sys.exit("STOP --said is empty: only the developer's answer in the chat is an approval")
    if not files[part]:
        sys.exit("STOP there is no log yet" if part == "code" else f"STOP there is no {part} file")
    if part == "story" and "(???)" in content(files["story"]):
        sys.exit("STOP the story still has open questions, marked (???)")
    if part != "story" and result["story"] != "approved":
        sys.exit(f"STOP the story is not approved: {result['story']}")
    if part == "code" and result["plan"] != "approved":
        sys.exit(f"STOP the plan is not approved: {result['plan']}")
    if part == "code" and log_state(files["code"]) != "done":
        sys.exit("STOP the log still says: in progress")
    entry = {"on": now, "said": args.said.strip()}
    if part == "code":
        repos = {name_of(repo): repo for repo in repositories()}
        names = [Path(name).as_posix().rstrip("/") for name in args.repo] or list(repos)
        unknown = [name for name in names if name not in repos]
        if unknown or not names:
            sys.exit(f"STOP not a git repository of this solution: {', '.join(unknown) or 'none found'}")
        entry["repos"] = {n: {"tree": snapshot(repos[n]), "branch": git(repos[n], "branch", "--show-current")} for n in names}
        entry["plan"] = content_hash(files["plan"])
    else:
        entry.update(hash=content_hash(files[part]), text=content(files[part]))
    if part == "plan":
        entry["story"] = content_hash(files["story"])
    state.setdefault("approved", {})[part] = entry


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status").add_argument("story", nargs="?")
    sub = commands.add_parser("approve")
    sub.add_argument("story")
    sub.add_argument("part", choices=["story", "plan", "code"])
    sub.add_argument("--said", required=True, help="the developer's own words from the chat")
    sub.add_argument("--repo", action="append", default=[], help="code only: a repository that the plan touches")
    sub = commands.add_parser("ticket")
    sub.add_argument("story")
    answer = sub.add_mutually_exclusive_group(required=True)
    answer.add_argument("--said", help="the developer's own words from the chat")
    answer.add_argument("--none", action="store_true", help="there is no tracker, or nothing differs from the ticket")
    sub = commands.add_parser("pr")
    sub.add_argument("story")
    sub.add_argument("url")
    commands.add_parser("done").add_argument("story")
    args = parser.parse_args()

    if args.command == "status" and not args.story:
        states = sorted((DOCS / "flow").glob("**/*.json"))
        for path in states:
            key = path.relative_to(DOCS / "flow").with_suffix("").as_posix()
            print(f"{key}: {evaluate(files_of(key), load(path))[1]}")
        print(f"{len(states)} stories with a saved state")
        return

    key = story_key(args.story)
    path, files = DOCS / "flow" / f"{key}.json", files_of(key)
    state = load(path)
    if args.command == "approve":
        approve(args, files, state)
    if args.command == "ticket":
        if evaluate(files, state)[0]["story"] != "approved":
            sys.exit("STOP the story is not approved")
        if not args.none and not args.said.strip():
            sys.exit("STOP --said is empty")
        state["ticket"] = args.said.strip() if args.said else "none"
    if args.command == "pr":
        if evaluate(files, state)[0]["code"] != "approved":
            sys.exit("STOP the code is not approved")
        state["prs"] = [*(url for url in state.get("prs", []) if url != args.url), args.url]
        state["published"] = trees(state["approved"]["code"])
    if args.command == "done":
        if not state.get("prs"):
            sys.exit("STOP there is no pull request for this story yet")
        state["done"] = datetime.datetime.now().isoformat(timespec="seconds")
    if args.command != "status":
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    report(key, files, state)


if __name__ == "__main__":
    main()
