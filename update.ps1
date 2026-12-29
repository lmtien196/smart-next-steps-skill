#Requires -Version 7.0
[CmdletBinding()]
param(
    # Restrict discovery to one skills directory for isolated installations.
    [string]$SkillsDir
)

$ErrorActionPreference = 'Stop'
$name = 'smart-next-steps'
$relative = "skills/$name"
$upstream = 'https://github.com/lmtien196/smart-next-steps-skill.git'
$userRoot = [Environment]::GetFolderPath('UserProfile')
$codexRoot = if ($env:CODEX_HOME) { [IO.Path]::GetFullPath($env:CODEX_HOME) } else { Join-Path $userRoot '.codex' }
if ($SkillsDir) {
    $roots = @([IO.Path]::GetFullPath($SkillsDir))
    $codexRoot = Split-Path $roots[0] -Parent
} else {
    $roots = @((Join-Path $codexRoot 'skills'), (Join-Path $userRoot '.agents/skills'))
}

function Invoke-ReleaseGit {
    $output = & git -C $checkout @args
    if ($LASTEXITCODE) { throw "Git failed while checking $upstream." }
    return $output
}

# Compare the complete tree, including hidden files and empty directories.
# A Windows checkout may have converted all tracked text from LF to CRLF.
function Get-SkillSnapshot([string]$Directory, [switch]$WindowsText) {
    $root = Get-Item -LiteralPath $Directory -Force
    if (!$root.PSIsContainer -or $root.Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)) {
        throw "Cannot safely update linked or invalid directory: $Directory"
    }
    $entries = [Collections.Generic.List[string]]::new()
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        foreach ($item in Get-ChildItem -LiteralPath $Directory -Recurse -Force) {
            if ($item.Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)) {
                throw "Cannot safely update linked entry: $($item.FullName)"
            }
            $path = [IO.Path]::GetRelativePath($Directory, $item.FullName)
            if ($item.PSIsContainer) {
                $entries.Add("dir $path")
                continue
            }
            $bytes = [IO.File]::ReadAllBytes($item.FullName)
            if ($WindowsText -and $item.Extension -in '.md', '.yaml', '.yml') {
                $text = [Text.Encoding]::UTF8.GetString($bytes)
                $bytes = [Text.Encoding]::UTF8.GetBytes(($text -replace '(?<!\r)\n', "`r`n"))
            }
            $entries.Add("$([Convert]::ToBase64String($sha.ComputeHash($bytes))) $path")
        }
    } finally {
        $sha.Dispose()
    }
    $entries.Sort([StringComparer]::Ordinal)
    return ConvertTo-Json -InputObject $entries.ToArray() -Compress
}

function Test-Release([string]$Snapshot) {
    return ($Snapshot -ceq (Get-SkillSnapshot $source) -or
            $Snapshot -ceq (Get-SkillSnapshot $source -WindowsText))
}

function Update-Installation {
    $candidates = foreach ($dir in $roots) {
        $item = Join-Path $dir $name
        $previous = Join-Path (Split-Path $dir -Parent) ".$name-previous"
        if ((Test-Path -LiteralPath $item) -or (Test-Path -LiteralPath $previous)) { $item }
    }
    if (@($candidates).Count -gt 1) {
        Write-Output 'preserved: multiple installations found'
        return
    }
    $dest = if ($candidates) { $candidates } else { Join-Path $roots[0] $name }
    $parent = Split-Path $dest -Parent
    $container = Split-Path $parent -Parent
    $previous = Join-Path $container ".$name-previous"
    if (Test-Path -LiteralPath $previous) {
        if (Test-Path -LiteralPath $dest) {
            throw "Both versions exist after an interrupted update. Inspect $previous and $dest."
        }
        [IO.Directory]::Move($previous, $dest)
        Write-Output "Recovered $dest"
    }
    $before = $null
    if (Test-Path -LiteralPath $dest) {
        $before = Get-SkillSnapshot $dest
        if (Test-Release $before) {
            Write-Output "current: $dest ($revision)"
            return
        }
        # Older installations predate update receipts. Only accept exact
        # published versions, never a mixture of files from different releases.
        $known = $false
        $history = Invoke-ReleaseGit log --first-parent --format=%H HEAD -- $relative
        foreach ($commit in ($history | Select-Object -Skip 1)) {
            Invoke-ReleaseGit restore "--source=$commit" --staged --worktree -- $relative
            if ((Test-Path -LiteralPath $source) -and (Test-Release $before)) {
                $known = $true
                break
            }
        }
        if (!$known) {
            Write-Output "preserved: personal changes or unknown version at $dest"
            return
        }
        Invoke-ReleaseGit restore --source=HEAD --staged --worktree -- $relative
    }

    [IO.Directory]::CreateDirectory($parent) | Out-Null
    $stage = Join-Path $container ".$name-stage-$runId"
    Copy-Item -LiteralPath $source -Destination $stage -Recurse -Force
    if ((Get-SkillSnapshot $stage) -cne $latest) { throw "Incomplete staged release at $stage" }
    if ($null -eq $before) {
        [IO.Directory]::Move($stage, $dest)
        Write-Output "installed: $dest ($revision)"
        return
    }
    [IO.Directory]::Move($dest, $previous)
    try {
        if ((Get-SkillSnapshot $previous) -cne $before) { throw 'Skill changed during update.' }
        [IO.Directory]::Move($stage, $dest)
    } catch {
        if (![IO.Directory]::Exists($dest)) { [IO.Directory]::Move($previous, $dest) }
        throw
    }
    $backup = Join-Path $container "$name.before-update-$runId"
    [IO.Directory]::Move($previous, $backup)
    Write-Output "updated: $dest ($revision). Backup: $backup"
}

$runId = [guid]::NewGuid().ToString('N')
$tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
$checkout = Join-Path $tempRoot "smart-next-release-$runId"
$source = Join-Path $checkout $relative
[IO.Directory]::CreateDirectory($codexRoot) | Out-Null
$lock = [IO.FileStream]::new((Join-Path $codexRoot '.smart-next-steps-install.lock'),
    'OpenOrCreate', 'ReadWrite', 'None', 4096, [IO.FileOptions]::DeleteOnClose)
try {
    New-Item -ItemType Directory -Path $checkout -ErrorAction Stop | Out-Null
    try {
        & git -c core.autocrlf=false clone --quiet --no-tags --single-branch --branch main $upstream $checkout
        if ($LASTEXITCODE) { throw 'Failed to fetch main. Retry when GitHub is available.' }
        Invoke-ReleaseGit config core.autocrlf false
        $revision = Invoke-ReleaseGit rev-parse --short HEAD
        foreach ($file in 'SKILL.md', 'agents/openai.yaml', 'references/design-notes.md') {
            if (![IO.File]::Exists((Join-Path $source $file))) { throw "Missing release file: $file" }
        }
        $latest = Get-SkillSnapshot $source
        if ([IO.File]::ReadAllText((Join-Path $source 'SKILL.md')) -cnotmatch '(?m)^name: smart-next-steps\s*$') {
            throw "Unexpected skill identity at $revision"
        }
        Update-Installation
    } finally {
        $actual = Get-Item -LiteralPath $checkout -Force
        if ($actual.FullName -eq $checkout -and !$actual.LinkType) {
            Remove-Item -LiteralPath $checkout -Recurse -Force
        }
    }
} finally {
    $lock.Dispose()
}
