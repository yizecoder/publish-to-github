#!/usr/bin/env python3
"""Publish a local folder or git repository to GitHub quickly."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def run(args: list[str], cwd: Path | None = None, capture: bool = False, check: bool = True) -> str:
    proc = subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    if check and proc.returncode != 0:
        detail = ""
        if capture:
            detail = f"\nstdout: {proc.stdout.strip()}\nstderr: {proc.stderr.strip()}"
        fail(f"Command failed: {' '.join(args)}{detail}")
    return proc.stdout.strip() if capture else ""


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def sanitize_repo_name(name: str) -> str:
    repo = re.sub(r"\s+", "-", name.strip())
    repo = re.sub(r"[^A-Za-z0-9._-]", "-", repo).strip(".-_")
    if not repo:
        fail("Cannot derive a GitHub repository name from source path.")
    return repo


def gh_repo_exists(owner: str, repo: str) -> bool:
    proc = subprocess.run(
        ["gh", "api", f"repos/{owner}/{repo}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    return proc.returncode == 0


def ensure_git_repo(path: Path, default_branch: str) -> str:
    if not (path / ".git").is_dir():
        proc = subprocess.run(["git", "-C", str(path), "init", "-b", default_branch], text=True)
        if proc.returncode != 0:
            run(["git", "-C", str(path), "init"])
            run(["git", "-C", str(path), "checkout", "-B", default_branch])

    branch = run(["git", "-C", str(path), "branch", "--show-current"], capture=True)
    if not branch:
        branch = default_branch
        run(["git", "-C", str(path), "checkout", "-B", branch])
    return branch


def ensure_readme(path: Path, repo: str) -> None:
    readme = path / "README.md"
    if not readme.exists():
        readme.write_text(f"# {repo}\n\nPublished from a local directory.\n", encoding="utf-8")


def ensure_license(path: Path, owner: str) -> None:
    license_path = path / "LICENSE"
    if license_path.exists():
        return
    year = dt.datetime.now().year
    license_text = f"""MIT License

Copyright (c) {year} {owner}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
    license_path.write_text(license_text, encoding="utf-8")


def commit_if_needed(path: Path, message: str) -> None:
    run(["git", "-C", str(path), "add", "-A"])
    staged = run(["git", "-C", str(path), "diff", "--cached", "--name-only"], capture=True)
    if staged:
        run(["git", "-C", str(path), "commit", "-m", message])


def set_origin(path: Path, remote_url: str) -> None:
    remotes = run(["git", "-C", str(path), "remote"], capture=True).splitlines()
    if "origin" in remotes:
        run(["git", "-C", str(path), "remote", "set-url", "origin", remote_url])
    else:
        run(["git", "-C", str(path), "remote", "add", "origin", remote_url])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Publish a local folder or git repo to GitHub.")
    parser.add_argument("--source-path", required=True, help="Local folder to publish.")
    parser.add_argument("--repo-name", default="", help="GitHub repository name. Defaults to folder name.")
    parser.add_argument("--description", default="", help="GitHub repository description.")
    parser.add_argument("--commit-message", default="Initial commit", help="Commit message.")
    parser.add_argument("--default-branch", default="main", help="Branch for newly initialized repos.")
    parser.add_argument("--private", action="store_true", help="Create a private repository.")
    parser.add_argument("--no-readme", action="store_true", help="Do not create README.md when missing.")
    parser.add_argument("--no-license", action="store_true", help="Do not create LICENSE when missing.")
    parser.add_argument("--dry-run", action="store_true", help="Check inputs and GitHub state without writing.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source = Path(args.source_path).expanduser().resolve()
    if not source.is_dir():
        fail(f"Source path is not a directory: {source}")

    for command in ("git", "gh"):
        if not command_exists(command):
            fail(f"{command} is not available in PATH.")

    run(["gh", "auth", "status"])
    user_json = run(["gh", "api", "user"], capture=True)
    owner = json.loads(user_json).get("login", "")
    if not owner:
        fail("Cannot detect GitHub login from gh api user.")

    repo = sanitize_repo_name(args.repo_name or source.name)
    description = args.description or f"Published from local directory {repo}"

    if args.dry_run:
        print(json.dumps(
            {
                "dry_run": True,
                "repo_url": f"https://github.com/{owner}/{repo}",
                "branch": args.default_branch,
                "repo_exists": gh_repo_exists(owner, repo),
                "source_path": str(source),
            },
            ensure_ascii=False,
            indent=2,
        ))
        return

    branch = ensure_git_repo(source, args.default_branch)
    if not args.no_readme:
        ensure_readme(source, repo)
    if not args.no_license:
        ensure_license(source, owner)

    commit_if_needed(source, args.commit_message)

    repo_existed = gh_repo_exists(owner, repo)
    if not repo_existed:
        private_value = "true" if args.private else "false"
        run([
            "gh",
            "api",
            "user/repos",
            "-X",
            "POST",
            "-f",
            f"name={repo}",
            "-f",
            f"description={description}",
            "-F",
            f"private={private_value}",
        ])

    remote_url = f"https://github.com/{owner}/{repo}.git"
    set_origin(source, remote_url)
    run(["git", "-C", str(source), "push", "-u", "origin", branch])
    commit = run(["git", "-C", str(source), "rev-parse", "--short", "HEAD"], capture=True)

    print(json.dumps(
        {
            "repo_url": f"https://github.com/{owner}/{repo}",
            "remote_url": remote_url,
            "branch": branch,
            "commit": commit,
            "created": not repo_existed,
            "source_path": str(source),
        },
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
