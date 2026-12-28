#!/usr/bin/env python3
"""Bump the version of apps that follow a moving image tag.

Reads .github/app-updates.yaml, looks up each app's newest upstream version
and, when it's newer than the app's config.yaml `version`, writes it there
(and into the Dockerfile's io.hass.version label, if any) and commits it,
one commit per app. Pushing is left to the workflow.

Each bump also adds an entry to the app's CHANGELOG.md with the upstream
release notes of the versions it skips over, newest first. Home Assistant
shows that file in the app's update dialog. An app whose CHANGELOG.md has no
entry for its current version gets one too (the notes since the version it
had before), so a changelog exists before the next bump.

  python .github/scripts/app_updates.py [--app NAME] [--dry-run]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import yaml
from packaging.version import InvalidVersion, Version

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / ".github" / "app-updates.yaml"
VERSION_LINE = re.compile(r'^(version:\s*)(["\']?)([^"\'\s#]+)\2', re.M)
LABEL = re.compile(r'(io\.hass\.version=")([^"]*)(")')

GH_API = "https://api.github.com"
MAX_VERSIONS = 10      # upstream versions listed in one changelog entry
MAX_NOTE_CHARS = 6000  # longer release notes are cut, with a link to the rest
ATX = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
VERSION_IN = re.compile(r"[vV]?(\d+(?:\.\d+)+(?:-?[A-Za-z]+\.?\d*)?)")


def parse(v: str):
    try:
        return Version(v)
    except InvalidVersion:
        return None


def strip_v(tag: str) -> str:
    return tag[1:] if tag[:1] in ("v", "V") else tag


def stable(v) -> bool:
    return v is not None and not v.is_prerelease and not v.is_devrelease


def http_get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "ha-apps-app-updates"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith(GH_API):
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github+json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def release_tags(repo: str) -> dict:
    """Stable release tags of `repo`: {Version: tag}."""
    out = subprocess.run(["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}"],
                         check=True, capture_output=True, text=True).stdout
    tags = {}
    for line in out.splitlines():
        tag = line.rsplit("refs/tags/", 1)[-1].strip()
        v = parse(strip_v(tag))
        if stable(v):
            tags.setdefault(v, tag)
    return tags


def latest_tag(repo: str) -> str:
    tags = release_tags(repo)
    if not tags:
        raise RuntimeError(f"no release tags found in {repo}")
    return strip_v(tags[max(tags)])


def raw_file(repo: str, branch: str, path: str) -> str:
    return http_get(f"https://raw.githubusercontent.com/{repo}/{branch}/{path}")


def from_file(repo: str, branch: str, path: str, regex: str) -> str:
    url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
    text = raw_file(repo, branch, path)
    m = re.search(regex, text)
    if not m:
        raise RuntimeError(f"no match for {regex!r} in {url}")
    return m.group(1).strip()


def upstream_version(cfg: dict) -> str:
    src = cfg.get("source")
    if src == "github-tag":
        return latest_tag(cfg["repo"])
    if src == "github-file":
        return from_file(cfg["repo"], cfg.get("branch", "main"), cfg["path"], cfg["regex"])
    raise RuntimeError(f"unknown source {src!r}")


def git(*args):
    subprocess.run(["git", *args], cwd=ROOT, check=True)


def git_out(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


# ---------------------------------------------------------------- changelog

def setext_to_atx(lines: list) -> list:
    """Turn "Title" + "=====" / "-----" headings into "# Title" / "## Title"."""
    out, i, fenced = [], 0, False
    while i < len(lines):
        line = lines[i]
        if FENCE.match(line):
            fenced = not fenced
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if (not fenced and line.strip() and not ATX.match(line)
                and not re.match(r"\s*([-*+>|]|\d+[.)])\s", line)
                and len(nxt) >= 3 and set(nxt) in ({"="}, {"-"})):
            out.append(("# " if nxt[0] == "=" else "## ") + line.strip())
            i += 2
            continue
        out.append(line)
        i += 1
    return out


def file_sections(text: str, prereleases: bool = False) -> dict:
    """The version sections of a changelog file: {Version: (label, body)}.

    A version heading is one that names a version number; all of them share
    the highest level any of them has. A section runs to the next heading of
    that level or higher. Pre-releases are only included with `prereleases`.
    """
    lines = setext_to_atx(text.replace("\r\n", "\n").split("\n"))
    heads, fenced = [], False
    for i, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
        m = None if fenced else ATX.match(line)
        if m:
            vm = VERSION_IN.search(m.group(2))
            heads.append((i, len(m.group(1)), parse(vm.group(1)) if vm else None,
                          vm.group(1) if vm else None))
    levels = [lvl for _, lvl, v, _ in heads if v is not None]
    if not levels:
        return {}
    top = min(levels)
    sections = {}
    for n, (i, lvl, v, label) in enumerate(heads):
        if lvl != top or v is None or not (prereleases or stable(v)):
            continue
        end = next((j for j, l2, _, _ in heads[n + 1:] if l2 <= top), len(lines))
        sections.setdefault(v, (strip_v(label), "\n".join(lines[i + 1:end]).strip()))
    return sections


def releases(repo: str) -> dict:
    """Notes of the stable GitHub releases of `repo`: {Version: (label, url, body)}."""
    found = {}
    for page in range(1, 4):
        data = json.loads(http_get(f"{GH_API}/repos/{repo}/releases?per_page=100&page={page}"))
        for rel in data:
            if rel.get("draft") or rel.get("prerelease"):
                continue
            label = strip_v(rel.get("tag_name") or "")
            v = parse(label)
            if stable(v):
                found.setdefault(v, (label, rel.get("html_url") or "", rel.get("body") or ""))
        if len(data) < 100:
            break
    return found


def tidy(body: str, url: str) -> str:
    """Make release notes fit under the entry's headings: drop their own
    headings to level 4 or lower and cut very long notes."""
    lines = setext_to_atx(body.replace("\r\n", "\n").strip().split("\n"))
    fenced, levels = False, []
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced and ATX.match(line):
            levels.append(len(ATX.match(line).group(1)))
    shift = max(0, 4 - min(levels)) if levels else 0
    out, fenced = [], False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
        m = None if fenced else ATX.match(line)
        out.append("#" * min(6, len(m.group(1)) + shift) + " " + m.group(2) if m else line)
    text = "\n".join(out).strip()
    if len(text) > MAX_NOTE_CHARS:
        text = text[:MAX_NOTE_CHARS].rsplit("\n", 1)[0].rstrip()
        text += f"\n\n… [read the rest]({url})"
    return text


def upstream_notes(cfg: dict, lo, hi: str) -> tuple:
    """Notes for the upstream versions after `lo` up to and including `hi`,
    newest first: ([(label, url, body)], link to everything upstream).
    With no `lo` only `hi` itself is listed."""
    repo, src = cfg["repo"], cfg.get("source")
    hv = parse(hi)

    def wanted(v):
        return v == hv if lo is None else lo < v <= hv

    found = {}
    if cfg.get("changelog"):
        branch = cfg.get("changelog_branch") or cfg.get("branch", "main")
        url = f"https://github.com/{repo}/blob/{branch}/{cfg['changelog']}"
        more = url
        for v, (label, body) in file_sections(raw_file(repo, branch, cfg["changelog"]),
                                                hv.is_prerelease).items():
            if wanted(v):
                found[v] = (label, url, body)
    elif src == "github-tag":
        more = f"https://github.com/{repo}/releases"
        for v, (label, url, body) in releases(repo).items():
            if wanted(v):
                found[v] = (label, url, body)
    else:
        more = f"https://github.com/{repo}/commits/{cfg.get('branch', 'main')}"
    if src == "github-tag":
        for v, tag in release_tags(repo).items():
            if wanted(v) and v not in found:
                found[v] = (strip_v(tag), f"https://github.com/{repo}/releases/tag/{tag}", "")
    if hv not in found:
        found[hv] = (hi, more, "")
    return [found[v] for v in sorted(found, reverse=True)], more


def changelog_entry(version: str, notes: list, more: str) -> str:
    out = [f"## {version}", ""]
    for label, url, body in notes[:MAX_VERSIONS]:
        out += [f"### Upstream [{label}]({url})", ""]
        out += [tidy(body, url) if body.strip() else f"No release notes. [View on GitHub]({url})", ""]
    if len(notes) > MAX_VERSIONS:
        rest = len(notes) - MAX_VERSIONS
        out += [f"… and {rest} older upstream release{'s' * (rest > 1)}. [View all on GitHub]({more})", ""]
    return "\n".join(out).rstrip() + "\n"


def has_entry(path: Path, version: str) -> bool:
    return path.is_file() and re.search(rf"^## {re.escape(version)}\s*$", path.read_text(), re.M) is not None


def add_entry(path: Path, entry: str):
    rest = path.read_text() if path.is_file() else ""
    rest = re.sub(r"\A\s*# Changelog[^\n]*\n", "", rest).strip()
    path.write_text("# Changelog\n\n" + entry + ("\n" + rest + "\n" if rest else ""))


def previous_version(name: str, cur: str):
    """The version the app had before `cur`, from the git history."""
    for sha in git_out("log", "--format=%H", "--", f"{name}/config.yaml").split():
        try:
            m = VERSION_LINE.search(git_out("show", f"{sha}:{name}/config.yaml"))
        except subprocess.CalledProcessError:
            continue
        if m and m.group(3) != cur:
            return m.group(3)
    return None


def write_changelog(name: str, cfg: dict, lo, version: str, dry_run: bool):
    """Add the entry for `version`; returns the changed path, or None."""
    path = ROOT / name / "CHANGELOG.md"
    try:
        notes, more = upstream_notes(cfg, lo, version)
    except Exception as e:  # missing notes shouldn't hold back the update
        print(f"{name}: couldn't get the release notes: {e}")
        more = f"https://github.com/{cfg['repo']}"
        notes = [(version, more, "")]
    entry = changelog_entry(version, notes, more)
    if dry_run:
        print("    " + entry.rstrip().replace("\n", "\n    "))
        return None
    add_entry(path, entry)
    return str(path.relative_to(ROOT))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", help="only check this app")
    ap.add_argument("--dry-run", action="store_true", help="report, change nothing")
    args = ap.parse_args()

    apps = (yaml.safe_load(CONFIG.read_text()) or {}).get("apps") or {}
    if args.app:
        if args.app not in apps:
            print(f"{args.app}: not in {CONFIG.name}")
            return 1
        apps = {args.app: apps[args.app]}

    failed = 0
    for name, cfg in apps.items():
        conf = ROOT / name / "config.yaml"
        if not conf.is_file():
            print(f"{name}: skipped, no {name}/config.yaml")
            continue
        try:
            new = upstream_version(cfg)
        except Exception as e:  # one broken source shouldn't stop the rest
            print(f"{name}: couldn't get the upstream version: {e}")
            failed += 1
            continue
        text = conf.read_text()
        m = VERSION_LINE.search(text)
        if not m:
            print(f"{name}: no version in config.yaml")
            failed += 1
            continue
        cur = m.group(3)
        cur_v, new_v = parse(cur), parse(new)
        if new_v is None:
            print(f"{name}: upstream version {new!r} isn't a version number")
            failed += 1
            continue
        if cur_v is not None and new_v <= cur_v:
            print(f"{name}: up to date ({cur}, upstream {new})")
            if not has_entry(ROOT / name / "CHANGELOG.md", cur):
                print(f"{name}: adding the changelog for {cur}")
                prev = parse(previous_version(name, cur) or "")
                changed = write_changelog(name, cfg, prev, cur, args.dry_run)
                if changed:
                    git("add", changed)
                    git("commit", "-q", "-m", f"{name}: add the changelog for {cur}")
            continue
        print(f"{name}: {cur} -> {new}")
        if args.dry_run:
            write_changelog(name, cfg, cur_v, new, True)
            continue
        conf.write_text(VERSION_LINE.sub(lambda x: f'{x.group(1)}"{new}"', text, count=1))
        changed = [str(conf.relative_to(ROOT))]
        log = write_changelog(name, cfg, cur_v, new, False)
        if log:
            changed.append(log)
        dockerfile = ROOT / name / "Dockerfile"
        if dockerfile.is_file():
            d = dockerfile.read_text()
            if LABEL.search(d):
                dockerfile.write_text(LABEL.sub(lambda x: f"{x.group(1)}{new}{x.group(3)}", d))
                changed.append(str(dockerfile.relative_to(ROOT)))
        git("add", *changed)
        git("commit", "-q", "-m", f"{name}: update to {new}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
