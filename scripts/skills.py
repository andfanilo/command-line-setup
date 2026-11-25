#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# ///
"""Compare the vendored agent skills in home/dot_claude/skills with their upstream repos.

Run with uv on Windows or Unix:

    uv run scripts/skills.py status
    uv run scripts/skills.py diff principle-prove-it-works
    uv run scripts/skills.py resolve [--write]
    uv run scripts/skills.py pull principle-prove-it-works
    uv run scripts/skills.py mark grilling

skills-upstream.json says where each skill comes from and which upstream commit
was last reviewed. Each skill has a status:

- tracked: the copy equals upstream at `reviewed`; `pull` replaces it with upstream head.
- patched: small local edits on top of `reviewed`, listed in `note`; merge by hand, then `mark`.
- fork: rewritten here; read upstream changes for ideas, then `mark`.
- personal: no upstream tracked.

`drop_frontmatter` keys are removed from upstream before every comparison, so
removing `disable-model-invocation` doesn't count as an edit.
Only `pull` and `mark` (and `resolve --write`) change files.
Upstream repos are cached as blobless bare clones; git must be on PATH.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "skills-upstream.json"
SKILLS = ROOT / "home" / "dot_claude" / "skills"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "skills-upstream"

Tree = dict[str, bytes]  # relative target path -> normalized content


def git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True).stdout


class Source:
    """One upstream repository, cached as a blobless bare clone."""

    def __init__(self, name: str, spec: dict, offline: bool) -> None:
        self.name, self.url, self.ref = name, spec["repo"], spec.get("ref", "main")
        self.ignore = tuple(spec.get("ignore", []))
        self.dir = CACHE / name
        if not self.dir.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "clone", "--quiet", "--bare", "--filter=blob:none", self.url, str(self.dir)], check=True)
        elif not offline:
            git(self.dir, "fetch", "--quiet", "--filter=blob:none", "origin", f"+refs/heads/{self.ref}:refs/heads/{self.ref}")
        self.head = git(self.dir, "rev-parse", self.ref).decode().strip()

    def tree(self, commit: str, path: str, drop: list[str]) -> Tree:
        names = git(self.dir, "ls-tree", "-r", "--name-only", commit, "--", spec(path)).decode().splitlines()
        out: Tree = {}
        for full in names:
            rel = full[len(path) + 1 :] if path else full
            if rel.startswith(self.ignore):
                continue
            out[rel] = normalize(rel, git(self.dir, "show", f"{commit}:{full}"), drop)
        return out

    def history(self, path: str) -> list[str]:
        return git(self.dir, "log", "--format=%H", self.head, "--", spec(path)).decode().split()

    def commits_between(self, old: str, path: str) -> int:
        return int(git(self.dir, "rev-list", "--count", f"{old}..{self.head}", "--", spec(path)).decode())


def spec(path: str) -> str:
    """Git pathspec for a skill folder; an empty path means the repository root."""
    return path + "/" if path else "."


def normalize(rel: str, data: bytes, drop: list[str]) -> bytes:
    """CRLF to LF, and drop the frontmatter keys this setup removes on purpose."""
    data = data.replace(b"\r\n", b"\n")
    if rel == "SKILL.md" and drop and data.startswith(b"---\n"):
        end = data.find(b"\n---\n", 4)
        if end != -1:
            head = [line for line in data[4:end].split(b"\n") if line.split(b":", 1)[0].decode() not in drop]
            data = b"---\n" + b"\n".join(head) + data[end:]
    return data


def to_target(source_rel: str) -> str:
    """chezmoi source name -> target name, per path part (dot_x -> .x, executable_x -> x)."""
    parts = []
    for part in source_rel.split("/"):
        part = part.removeprefix("executable_")
        parts.append("." + part[4:] if part.startswith("dot_") else part)
    return "/".join(parts)


def to_source(target_rel: str) -> str:
    return "/".join("dot_" + p[1:] if p.startswith(".") else p for p in target_rel.split("/"))


def local_tree(name: str) -> Tree:
    base = SKILLS / name
    return {
        to_target(p.relative_to(base).as_posix()): normalize("", p.read_bytes(), [])
        for p in sorted(base.rglob("*"))
        if p.is_file()
    }


def show_diff(a: Tree, b: Tree, a_label: str, b_label: str) -> bool:
    changed = False
    for rel in sorted(a.keys() | b.keys()):
        x, y = a.get(rel), b.get(rel)
        if x == y:
            continue
        changed = True
        try:
            xs = x.decode().splitlines(keepends=True) if x is not None else []
            ys = y.decode().splitlines(keepends=True) if y is not None else []
        except UnicodeDecodeError:
            print(f"binary {rel} differs")
            continue
        sys.stdout.writelines(difflib.unified_diff(xs, ys, f"{a_label}/{rel}", f"{b_label}/{rel}"))
    return changed


class Manifest:
    def __init__(self, offline: bool) -> None:
        self.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.offline = offline
        self._sources: dict[str, Source] = {}

    def save(self) -> None:
        MANIFEST.write_text(json.dumps(self.data, indent=2) + "\n", encoding="utf-8", newline="\n")

    def skill(self, name: str) -> dict:
        if name not in self.data["skills"]:
            sys.exit(f"{name}: not in {MANIFEST.name}")
        return self.data["skills"][name]

    def source(self, skill: dict) -> Source:
        name = skill["source"]
        if name not in self._sources:
            self._sources[name] = Source(name, self.data["sources"][name], self.offline)
        return self._sources[name]

    def upstream(self, skill: dict, commit: str) -> Tree:
        return self.source(skill).tree(commit, skill["path"], skill.get("drop_frontmatter", []))


def cmd_status(m: Manifest, _args) -> None:
    rows = [("skill", "status", "reviewed", "local vs reviewed", "upstream since review")]
    for name, s in sorted(m.data["skills"].items()):
        if s["status"] == "personal":
            rows.append((name, "personal", "-", "-", "-"))
            continue
        src, local, rev = m.source(s), local_tree(name), s.get("reviewed")
        if not rev:
            same = local == m.upstream(s, src.head)
            rows.append((name, s["status"], "unresolved", "= upstream head" if same else "differs from head", "run resolve"))
            continue
        here = "same" if local == m.upstream(s, rev) else "edited"
        n = src.commits_between(rev, s["path"])
        rows.append((name, s["status"], rev[:8], here, f"{n} commit(s)" if n else "none"))
    for name in sorted(p.name for p in SKILLS.iterdir() if p.is_dir()):
        if name not in m.data["skills"]:
            rows.append((name, "NOT IN MANIFEST", "-", "-", "-"))
    widths = [max(len(r[i]) for r in rows) for i in range(5)]
    for r in rows:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip())


def cmd_diff(m: Manifest, args) -> None:
    s = m.skill(args.name)
    src, rev = m.source(s), s.get("reviewed")
    head = m.upstream(s, src.head)
    if rev:
        print(f"## Upstream changes since review ({rev[:8]}..{src.head[:8]})")
        if not show_diff(m.upstream(s, rev), head, "reviewed", "upstream"):
            print("none")
    print(f"## Local copy vs upstream {src.head[:8]}")
    if not show_diff(head, local_tree(args.name), "upstream", "local"):
        print("same")


def cmd_resolve(m: Manifest, args) -> None:
    """For unresolved skills, find the newest upstream commit whose files equal the local copy."""
    for name, s in sorted(m.data["skills"].items()):
        if s["status"] == "personal" or s.get("reviewed"):
            continue
        src, local = m.source(s), local_tree(name)
        match = next((c for c in src.history(s["path"]) if m.upstream(s, c) == local), None)
        if match:
            behind = src.commits_between(match, s["path"])
            print(f"{name}: matches upstream {match[:8]} ({behind} later commit(s) touch it)")
            if args.write:
                s["reviewed"] = match
        else:
            print(f"{name}: no upstream version matches; local edits on top of an unknown base")
    if args.write:
        m.save()


def cmd_pull(m: Manifest, args) -> None:
    s = m.skill(args.name)
    if s["status"] != "tracked":
        sys.exit(f"{args.name} is {s['status']}: merge upstream changes by hand, then run `mark`.")
    src = m.source(s)
    tree = m.upstream(s, src.head)
    base = SKILLS / args.name
    shutil.rmtree(base, ignore_errors=True)
    for rel, data in tree.items():
        path = base / to_source(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    s["reviewed"] = src.head
    m.save()
    print(f"{args.name}: now upstream {src.head[:8]}. Run `chezmoi apply` to install it.")


def cmd_mark(m: Manifest, args) -> None:
    s = m.skill(args.name)
    s["reviewed"] = args.commit or m.source(s).head
    m.save()
    print(f"{args.name}: reviewed = {s['reviewed'][:8]}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--offline", action="store_true", help="use the cached clones without fetching")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="one line per skill")
    d = sub.add_parser("diff", help="upstream changes since review, and local copy vs upstream")
    d.add_argument("name")
    r = sub.add_parser("resolve", help="find the upstream commit each unresolved copy came from")
    r.add_argument("--write", action="store_true", help="record the matches as reviewed")
    u = sub.add_parser("pull", help="replace a tracked skill with upstream head and mark it reviewed")
    u.add_argument("name")
    k = sub.add_parser("mark", help="record a hand-merged fork as reviewed at upstream head")
    k.add_argument("name")
    k.add_argument("--commit")
    args = p.parse_args()
    m = Manifest(args.offline)
    {"status": cmd_status, "diff": cmd_diff, "resolve": cmd_resolve, "pull": cmd_pull, "mark": cmd_mark}[args.cmd](m, args)


if __name__ == "__main__":
    main()
