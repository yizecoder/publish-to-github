# publish-to-github

A Codex skill for publishing a local folder or existing git repository to GitHub quickly.

It is designed for this workflow:

- Initialize git when the folder is not a repo.
- Create a public GitHub repo when the remote does not exist.
- Commit local changes.
- Set `origin`.
- Push to GitHub.
- Return only the repo URL, branch, and commit.

## Install

Copy this folder into your Codex skills directory:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\publish-to-github"
```

## Use

After installing, ask Codex:

```text
把这个本地目录发布到 GitHub，远程没有就自动创建公开仓库。
```

Or run the bundled script directly:

```powershell
& "$env:USERPROFILE\.codex\skills\publish-to-github\scripts\publish_to_github.ps1" `
  -SourcePath "C:\path\to\project" `
  -RepoName "my-project" `
  -CommitMessage "Initial commit"
```

For a no-write preflight:

```powershell
& "$env:USERPROFILE\.codex\skills\publish-to-github\scripts\publish_to_github.ps1" `
  -SourcePath "C:\path\to\project" `
  -RepoName "my-project" `
  -DryRun
```

## Requirements

- Git
- GitHub CLI (`gh`)
- An authenticated GitHub session: `gh auth status`
