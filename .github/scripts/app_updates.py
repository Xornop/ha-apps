#!/usr/bin/env python3
"""Bump the version of apps that follow a moving image tag.

Reads .github/app-updates.yaml, looks up each app's newest upstream version
and, when it's newer than the app's config.yaml `version`, writes it there
(and into the Dockerfile's io.hass.version label, if any) and commits it,
one commit per app. Pushing is left to the workflow.

  python .github/scripts/app_updates.py [--app NAME] [--dry-run]
"""
import argparse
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


def parse(v: str):
    try:
        return Version(v)
    except InvalidVersion:
        return None


def latest_tag(repo: str) -> str:
    out = subprocess.run(["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}"],
                         check=True, capture_output=True, text=True).stdout
    best = None
    for line in out.splitlines():
        tag = line.rsplit("refs/tags/", 1)[-1].strip()
        name = tag[1:] if tag[:1] in ("v", "V") else tag
        v = parse(name)
        if v is None or v.is_prerelease or v.is_devrelease:
            continue
        if best is None or v > best[0]:
            best = (v, name)
    if not best:
        raise RuntimeError(f"no release tags found in {repo}")
    return best[1]


def from_file(repo: str, branch: str, path: str, regex: str) -> str:
    url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
    with urllib.request.urlopen(url, timeout=30) as r:
        text = r.read().decode("utf-8", "replace")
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
            continue
        print(f"{name}: {cur} -> {new}")
        if args.dry_run:
            continue
        conf.write_text(VERSION_LINE.sub(lambda x: f'{x.group(1)}"{new}"', text, count=1))
        changed = [str(conf.relative_to(ROOT))]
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
