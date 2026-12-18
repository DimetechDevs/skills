#!/usr/bin/env python3
"""Build and maintain tree.md: a navigable map of a project.

Every folder and file becomes a node with a one-line description, so an agent can
find the file it needs by reading one short file instead of scanning the project.

Re-running keeps existing descriptions, adds new nodes as TODO, and drops nodes
whose files no longer exist. Standard library only.

Usage:
  python tree.py [ROOT]                      build or refresh ROOT/tree.md
  python tree.py [ROOT] --check              report drift, change nothing (exit 1 if drifted)
  python tree.py [ROOT] --set "src/a.ts=What it does" --set "src/=What the folder holds"
"""
import argparse
import datetime
import fnmatch
import os
import re
import sys
from collections import Counter

IGNORE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "env",
    "dist", "build", "out", ".next", ".nuxt", ".svelte-kit", ".turbo", ".cache",
    "coverage", "target", ".idea", ".vscode", ".gradle", ".dart_tool", "Pods",
    "vendor", ".pytest_cache", ".mypy_cache", ".expo",
}
IGNORE_FILES = {
    ".DS_Store", "Thumbs.db", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "composer.lock", "poetry.lock", "Cargo.lock", "pubspec.lock", "Gemfile.lock",
}
IGNORE_SUFFIXES = (".pyc", ".pyo", ".min.js", ".min.css", ".map", ".log", ".swp")
ENV_KEEP = {".env.example", ".env.sample"}

START = "<!-- tree:start -->"
END = "<!-- tree:end -->"
TODO = "TODO"
INDENT = "  "
SEP = " — "  # " — "


def read_gitignore(root):
    pats = []
    path = os.path.join(root, ".gitignore")
    if os.path.isfile(path):
        with open(path, encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or line.startswith("!"):
                    continue
                pats.append(line.strip("/"))
    return pats


def is_ignored(name, rel, is_dir, opts):
    if rel == opts.out:
        return True
    if is_dir and name in IGNORE_DIRS:
        return True
    if not is_dir and (name in IGNORE_FILES or name.endswith(IGNORE_SUFFIXES)):
        return True
    if name.startswith(".env") and name not in ENV_KEEP:
        return True  # never list secret files
    for pat in opts.patterns:
        if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(rel, pat):
            return True
    return False


def walk(root, rel, level, opts, nodes):
    full = os.path.join(root, rel) if rel else root
    try:
        entries = sorted(os.scandir(full), key=lambda e: e.name.lower())
    except OSError:
        return
    dirs, files = [], []
    for e in entries:
        r = f"{rel}/{e.name}" if rel else e.name
        is_dir = e.is_dir(follow_symlinks=False)
        if is_ignored(e.name, r, is_dir, opts):
            continue
        (dirs if is_dir else files).append((e.name, r))

    for name, r in dirs:
        node = {"key": r + "/", "label": name + "/", "level": level, "deeper": 0}
        nodes.append(node)
        if level + 1 < opts.depth:
            walk(root, r, level + 1, opts, nodes)
        else:
            node["deeper"] = count_children(root, r, opts)

    if len(files) > opts.max_files:
        exts = Counter(os.path.splitext(n)[1] or "(no ext)" for n, _ in files)
        top = ", ".join(f"{ext}×{c}" for ext, c in exts.most_common(4))
        key = f"{rel}/(files)" if rel else "(files)"
        nodes.append({"key": key, "label": f"({len(files)} files: {top})",
                      "level": level, "deeper": 0})
    else:
        for name, r in files:
            nodes.append({"key": r, "label": name, "level": level, "deeper": 0})


def count_children(root, rel, opts):
    try:
        entries = list(os.scandir(os.path.join(root, rel)))
    except OSError:
        return 0
    n = 0
    for e in entries:
        r = f"{rel}/{e.name}"
        if not is_ignored(e.name, r, e.is_dir(follow_symlinks=False), opts):
            n += 1
    return n


def parse(path):
    """Return {key: description} from an existing tree.md, or None if absent."""
    if not os.path.isfile(path):
        return None
    desc, stack, inside = {}, [], False
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.strip() == START:
                inside = True
                continue
            if line.strip() == END:
                break
            if not inside or not line.strip().startswith("- "):
                continue
            level = (len(line) - len(line.lstrip(" "))) // 2
            left, sep, right = line.strip()[2:].partition(SEP)
            left = re.sub(r"\s*\{\+\d+ inside\}$", "", left).strip()
            del stack[level:]
            prefix = "".join(stack)
            if left.startswith("("):
                key = prefix + "(files)"
            elif left.endswith("/"):
                key = prefix + left
                stack.append(left)
            else:
                key = prefix + left
            desc[key] = right.strip() if sep else ""
    return desc


def render(nodes, descs, root_name, todo_count):
    today = datetime.date.today().isoformat()
    out = [
        "# Project tree",
        "",
        "> Map of this project. Find the node you need, then open ONLY that file or folder. "
        "Do not scan the project.",
        "> Search by keyword: `grep -i <word> tree.md`. "
        "Keep current: after adding, moving or deleting files, re-run the project-tree skill's "
        "`scripts/tree.py` and fill any `TODO`.",
        "",
        f"_Project: {root_name} · updated {today} · nodes without a description: {todo_count}_",
        "",
        START,
    ]
    for n in nodes:
        label = n["label"]
        if n["deeper"]:
            label += f" {{+{n['deeper']} inside}}"
        out.append(f"{INDENT * n['level']}- {label}{SEP}{descs[n['key']]}")
    out.append(END)
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--out", default="tree.md", help="file name, written inside ROOT")
    ap.add_argument("--depth", type=int, default=4, help="folder levels to expand (default 4)")
    ap.add_argument("--max-files", type=int, default=25,
                    help="folders with more files than this are summarised on one line")
    ap.add_argument("--ignore", action="append", default=[], help="extra glob to skip (repeatable)")
    ap.add_argument("--set", action="append", default=[], metavar="PATH=TEXT",
                    help="set a description (repeatable); folders may omit the trailing slash")
    ap.add_argument("--check", action="store_true", help="report drift only; do not write")
    opts = ap.parse_args()

    root = os.path.abspath(opts.root)
    if not os.path.isdir(root):
        sys.exit(f"Not a folder: {root}")
    opts.patterns = read_gitignore(root) + opts.ignore

    nodes = []
    walk(root, "", 0, opts, nodes)
    keys = [n["key"] for n in nodes]
    tree_path = os.path.join(root, opts.out)
    old = parse(tree_path)

    if opts.check:
        if old is None:
            print(f"No {opts.out} yet. Build it by running without --check.")
            sys.exit(1)
        new = [k for k in keys if k not in old]
        gone = [k for k in old if k not in set(keys)]
        todo = [k for k in keys if k in old and (not old[k] or old[k].upper() == TODO)]
        if not new and not gone:
            print(f"In sync ({len(keys)} nodes, {len(todo)} without a description).")
            sys.exit(0)
        print("Out of date:")
        for k in new[:40]:
            print(f"  + new      {k}")
        for k in gone[:40]:
            print(f"  - removed  {k}")
        print("Refresh by running without --check.")
        sys.exit(1)

    old = old or {}
    descs = {}
    gone = {k: v for k, v in old.items() if k not in set(keys) and v and v.upper() != TODO}
    by_base = {}
    for k, v in gone.items():
        by_base.setdefault(os.path.basename(k.rstrip("/")), []).append(v)
    for k in keys:
        d = old.get(k, "")
        if not d or d.upper() == TODO:
            # a moved or renamed node keeps its description when the name is unique
            cands = by_base.get(os.path.basename(k.rstrip("/")), [])
            d = cands[0] if k not in old and len(cands) == 1 else TODO
        descs[k] = d

    for item in opts.set:
        key, eq, text = item.partition("=")
        if not eq:
            sys.exit(f"--set needs PATH=TEXT, got: {item}")
        key = key.strip()
        if key not in descs and key + "/" in descs:
            key += "/"
        if key not in descs:
            print(f"warning: no node named {key!r}, skipped", file=sys.stderr)
            continue
        descs[key] = text.strip()

    todo = [k for k in keys if descs[k].upper() == TODO]
    text = render(nodes, descs, os.path.basename(root) or root, len(todo))
    tmp = tree_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, tree_path)

    added = [k for k in keys if k not in old]
    dropped = [k for k in old if k not in set(keys)]
    print(f"Wrote {tree_path}: {len(keys)} nodes, {len(added)} new, {len(dropped)} removed, "
          f"{len(todo)} need a description.")
    if todo:
        print("Needs a description:")
        for k in todo[:60]:
            print(f"  {k}")
        if len(todo) > 60:
            print(f"  ... and {len(todo) - 60} more (run again after filling these)")


if __name__ == "__main__":
    main()
