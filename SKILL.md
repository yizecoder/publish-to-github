---
name: publish-to-github
description: Publish a local folder or existing git repository to GitHub quickly. Use when the user asks to submit, push, publish, upload, or release a local project/directory/skill to GitHub, especially when the remote repo may not exist and Codex should create a public GitHub repo, commit local changes, set the remote, and push without opening a PR.
---

# Publish To GitHub

## Goal

Publish the specified local directory to GitHub with minimal back-and-forth. Default to a public repository, direct push to the working branch, and a concise final report containing only the repository URL, branch, and commit.

Do not open a PR unless the user explicitly asks for one.

## Fast Path

Prefer the cross-platform Python script:

```powershell
python ".\scripts\publish_to_github.py" `
  --source-path "<local-directory>" `
  --repo-name "<repo-name>" `
  --commit-message "Initial commit"
```

On Windows, the PowerShell script is also available:

```powershell
& ".\scripts\publish_to_github.ps1" `
  -SourcePath "<local-directory>" `
  -RepoName "<repo-name>" `
  -CommitMessage "Initial commit"
```

The scripts handle:

- `git init` when the directory is not already a repository.
- Minimal `README.md` creation when missing.
- Minimal MIT `LICENSE` creation when missing.
- `git add -A` and commit only when there are changes.
- GitHub owner detection through `gh api user`.
- Remote repo existence check through `gh api repos/{owner}/{repo}`.
- Public repo creation through `gh api user/repos` when absent.
- `origin` add/update and `git push -u origin <branch>`.

Use the GitHub API route instead of `gh repo create`; `gh repo create` previously produced a bad remote URL in this environment.

For a no-write preflight, add `-DryRun`. It checks path resolution, tool availability, GitHub login, repo naming, and whether the remote repo already exists.

## Defaults

- Visibility: public.
- Repository name: sanitized folder name, unless the user specifies one.
- Commit message: `Initial commit`, unless the user specifies one.
- Branch: current branch for existing repos; `main` for newly initialized repos.
- README: create a short one only when missing.
- License: create MIT only when missing.

## Manual Fallback

If the script cannot run, use this sequence:

```powershell
gh auth status
$user = (gh api user | ConvertFrom-Json).login
git -C "<dir>" init -b main
git -C "<dir>" add -A
git -C "<dir>" commit -m "Initial commit"
gh api user/repos -X POST -f name="<repo>" -f description="<description>" -F private=false
git -C "<dir>" remote add origin "https://github.com/$user/<repo>.git"
git -C "<dir>" push -u origin main
```

If the repo already exists, skip creation and set/update `origin`:

```powershell
git -C "<dir>" remote set-url origin "https://github.com/$user/<repo>.git"
```

## Reporting

Keep the final response short:

- GitHub URL.
- Branch.
- Commit hash.
- Whether the repo was created or already existed.
- Any real blocker, such as missing GitHub login.

Do not paste full command logs unless the user asks.
