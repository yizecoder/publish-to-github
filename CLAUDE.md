# Claude Code Instructions

Read `AGENTS.md` first.

When asked to publish a local folder or git repository to GitHub:

1. Prefer `scripts/publish_to_github.py`.
2. Use `scripts/publish_to_github.ps1` on Windows when PowerShell is the better fit.
3. Create a public GitHub repository by default.
4. Do not open a pull request unless explicitly requested.
5. Return only the repository URL, branch, and commit hash.
