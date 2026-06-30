# publish-to-github

Publish a local folder or existing git repository to GitHub quickly.

This repo is packaged for Codex, Claude Code, Cursor, OpenCode, Kimi, and other agent-style coding tools. The core workflow is intentionally simple:

- Initialize git when the folder is not a repo.
- Create a public GitHub repo when the remote does not exist.
- Commit local changes.
- Set `origin`.
- Push to GitHub.
- Return only the repo URL, branch, and commit.

## Who it is for

- Agent users who generate small tools, skills, templates, or demo projects locally.
- Solo developers who want a fast "local folder to GitHub repo" path.
- AI tutorial creators who frequently publish example repositories.
- Teams that want a lightweight default publishing SOP for non-sensitive utilities.

It is not a replacement for a formal team release flow with PR review, CI gates, release tags, and security review.

## Agent support

| Agent/tool | Entry point |
|---|---|
| Codex | `SKILL.md` |
| Claude Code | `CLAUDE.md` and `AGENTS.md` |
| Cursor | `.cursor/rules/publish-to-github.mdc` and `AGENTS.md` |
| OpenCode / Kimi / other agents | `AGENTS.md` |
| Manual CLI use | `scripts/publish_to_github.py` or `scripts/publish_to_github.ps1` |

## Requirements

- Git
- GitHub CLI (`gh`)
- Authenticated GitHub session:

```bash
gh auth status
```

## Install for Codex

Copy this folder into your Codex skills directory:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\publish-to-github"
```

Then ask Codex:

```text
把这个本地目录发布到 GitHub，远程没有就自动创建公开仓库。
```

## Use from any agent

Tell the agent:

```text
Read AGENTS.md, then publish this local directory to GitHub. If the remote repo does not exist, create a public repo, commit local changes, push to main, and return the repo URL, branch, and commit.
```

## Use from CLI

Cross-platform Python version:

```bash
python scripts/publish_to_github.py \
  --source-path /path/to/project \
  --repo-name my-project \
  --commit-message "Initial commit"
```

Windows PowerShell version:

```powershell
& ".\scripts\publish_to_github.ps1" `
  -SourcePath "C:\path\to\project" `
  -RepoName "my-project" `
  -CommitMessage "Initial commit"
```

No-write preflight:

```bash
python scripts/publish_to_github.py --source-path /path/to/project --repo-name my-project --dry-run
```

## Safety defaults

- Creates public repos by default.
- Does not open PRs by default.
- Creates a minimal README and MIT LICENSE only when missing.
- Does not delete or rewrite existing repository history.
- Uses `gh api` instead of `gh repo create` for predictable remote setup.
