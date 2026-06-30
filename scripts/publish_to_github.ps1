param(
    [Parameter(Mandatory = $true)]
    [string]$SourcePath,

    [string]$RepoName = "",
    [string]$Description = "",
    [string]$CommitMessage = "Initial commit",
    [string]$DefaultBranch = "main",
    [switch]$Private,
    [switch]$NoReadme,
    [switch]$NoLicense,
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Fail($Message) {
    Write-Error $Message
    exit 1
}

function Run($Command, [string[]]$Arguments) {
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        Fail "Command failed: $Command $($Arguments -join ' ')"
    }
}

function Capture($Command, [string[]]$Arguments) {
    $output = & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        Fail "Command failed: $Command $($Arguments -join ' ')"
    }
    return ($output | Out-String).Trim()
}

function Test-GhRepo($Owner, $Name) {
    $null = & gh api "repos/$Owner/$Name" 2>$null
    return $LASTEXITCODE -eq 0
}

function ConvertTo-RepoName($Name) {
    $repo = $Name.Trim() -replace '\s+', '-' -replace '[^A-Za-z0-9._-]', '-'
    $repo = $repo.Trim('.-_')
    if ([string]::IsNullOrWhiteSpace($repo)) {
        Fail "Cannot derive a GitHub repository name from source path."
    }
    return $repo
}

$resolved = Resolve-Path -LiteralPath $SourcePath -ErrorAction Stop
$dir = $resolved.Path
if (-not (Test-Path -LiteralPath $dir -PathType Container)) {
    Fail "SourcePath is not a directory: $dir"
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Fail "git is not available in PATH."
}
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Fail "GitHub CLI 'gh' is not available in PATH."
}

Run "gh" @("auth", "status")
$userJson = Capture "gh" @("api", "user")
$owner = ($userJson | ConvertFrom-Json).login
if ([string]::IsNullOrWhiteSpace($owner)) {
    Fail "Cannot detect GitHub login from gh api user."
}

if ([string]::IsNullOrWhiteSpace($RepoName)) {
    $RepoName = ConvertTo-RepoName (Split-Path -Leaf $dir)
} else {
    $RepoName = ConvertTo-RepoName $RepoName
}

if ([string]::IsNullOrWhiteSpace($Description)) {
    $Description = "Published from local directory $RepoName"
}

if ($DryRun) {
    $repoExisted = Test-GhRepo $owner $RepoName
    [ordered]@{
        dry_run = $true
        repo_url = "https://github.com/$owner/$RepoName"
        branch = $DefaultBranch
        repo_exists = $repoExisted
        source_path = $dir
    } | ConvertTo-Json -Depth 3
    exit 0
}

$gitDir = Join-Path $dir ".git"
$wasGitRepo = Test-Path -LiteralPath $gitDir -PathType Container
if (-not $wasGitRepo) {
    & git -C $dir init -b $DefaultBranch | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Run "git" @("-C", $dir, "init")
        Run "git" @("-C", $dir, "checkout", "-B", $DefaultBranch)
    }
}

$branch = (Capture "git" @("-C", $dir, "branch", "--show-current"))
if ([string]::IsNullOrWhiteSpace($branch)) {
    $branch = $DefaultBranch
    Run "git" @("-C", $dir, "checkout", "-B", $branch)
}

$readmePath = Join-Path $dir "README.md"
if (-not $NoReadme -and -not (Test-Path -LiteralPath $readmePath)) {
    Set-Content -LiteralPath $readmePath -Value "# $RepoName`n`nPublished from a local directory." -Encoding UTF8
}

$licensePath = Join-Path $dir "LICENSE"
if (-not $NoLicense -and -not (Test-Path -LiteralPath $licensePath)) {
    $year = (Get-Date).Year
    $license = @"
MIT License

Copyright (c) $year $owner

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
"@
    Set-Content -LiteralPath $licensePath -Value $license -Encoding UTF8
}

Run "git" @("-C", $dir, "add", "-A")
$staged = Capture "git" @("-C", $dir, "diff", "--cached", "--name-only")
if (-not [string]::IsNullOrWhiteSpace($staged)) {
    Run "git" @("-C", $dir, "commit", "-m", $CommitMessage)
}

$repoExisted = Test-GhRepo $owner $RepoName
if (-not $repoExisted) {
    $privateValue = if ($Private) { "true" } else { "false" }
    Run "gh" @("api", "user/repos", "-X", "POST", "-f", "name=$RepoName", "-f", "description=$Description", "-F", "private=$privateValue")
}

$remoteUrl = "https://github.com/$owner/$RepoName.git"
$remotes = Capture "git" @("-C", $dir, "remote")
if (($remotes -split "`n") -contains "origin") {
    Run "git" @("-C", $dir, "remote", "set-url", "origin", $remoteUrl)
} else {
    Run "git" @("-C", $dir, "remote", "add", "origin", $remoteUrl)
}

Run "git" @("-C", $dir, "push", "-u", "origin", $branch)

$commit = Capture "git" @("-C", $dir, "rev-parse", "--short", "HEAD")
$result = [ordered]@{
    repo_url = "https://github.com/$owner/$RepoName"
    remote_url = $remoteUrl
    branch = $branch
    commit = $commit
    created = (-not $repoExisted)
    source_path = $dir
}

$result | ConvertTo-Json -Depth 3
