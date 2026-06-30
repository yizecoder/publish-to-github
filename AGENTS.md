# Agent Instructions

Use this repository when the user wants to publish a local folder or existing git repository to GitHub quickly.

## Default behavior

- Publish directly to GitHub.
- Create a public repository when the remote repository does not exist.
- Do not open a pull request unless the user explicitly asks for one.
- Use the current branch for existing repositories.
- Use `main` for newly initialized repositories.
- Create a minimal `README.md` only when missing.
- Create a minimal MIT `LICENSE` only when missing.
- Return only the repository URL, branch, commit hash, and any real blocker.

## Preferred command

Use the cross-platform Python script when Python is available:

```bash
python scripts/publish_to_github.py --source-path "<local-directory>" --repo-name "<repo-name>" --commit-message "Initial commit"
```

On Windows, the PowerShell script is also available:

```powershell
& ".\scripts\publish_to_github.ps1" -SourcePath "<local-directory>" -RepoName "<repo-name>" -CommitMessage "Initial commit"
```

For a no-write preflight:

```bash
python scripts/publish_to_github.py --source-path "<local-directory>" --repo-name "<repo-name>" --dry-run
```

## Requirements

- `git` must be available.
- `gh` must be available and authenticated.
- Check authentication with `gh auth status`.

## Guardrails

- Do not publish private or sensitive code unless the user explicitly confirms it is safe.
- Use `--private` when the user asks for a private repository.
- Do not run destructive git commands such as `git reset --hard` or force push unless explicitly requested.
- Prefer `gh api user/repos` for repository creation instead of `gh repo create`.
