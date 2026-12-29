#Requires -Version 7.0
# Install the checked-out skill and its per-user Codex routing rule.
[CmdletBinding()]
param([switch]$Update)

if ($Update) {
    & (Join-Path $PSScriptRoot 'update.ps1')
    return
}

$ErrorActionPreference = 'Stop'
$utf8 = [Text.UTF8Encoding]::new($false, $true)
$userRoot = [Environment]::GetFolderPath('UserProfile')
$codexRoot = if ($env:CODEX_HOME) { [IO.Path]::GetFullPath($env:CODEX_HOME) } else { Join-Path $userRoot '.codex' }
$source = Join-Path $PSScriptRoot 'skills/smart-next-steps'
$skillRoot = Join-Path $codexRoot 'skills'
$destination = Join-Path $skillRoot 'smart-next-steps'
$shared = Join-Path $userRoot '.agents/skills/smart-next-steps'
$rule = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'evals/routing.md'), $utf8).Replace("`r`n", "`n").Trim()

function Find-CodexCommand {
    $command = Get-Command codex -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($command) { return $command.Source }
    if (Get-Command Get-AppxPackage -ErrorAction SilentlyContinue) {
        foreach ($package in Get-AppxPackage -Name OpenAI.Codex) {
            $exe = Join-Path $package.InstallLocation 'app/resources/codex.exe'
            if (Test-Path -LiteralPath $exe -PathType Leaf) { return $exe }
        }
    }
    throw 'Install Codex or put its CLI on PATH, then run install.ps1 again.'
}

function Get-ReaderChanges {
    $pending = @()
    $features = & $cli features list
    if ($LASTEXITCODE -ne 0) { throw 'Cannot read Codex features. Check config.toml and the Codex version.' }
    foreach ($name in 'host_skills_read', 'pathless_host_skills') {
        $line = $features | Where-Object { $_ -match "^\s*$name\s+" } | Select-Object -First 1
        if (!$line -or $line -match '\s(removed|deprecated)\s' -or $line -notmatch '\s(true|false)\s*$') {
            Write-Warning "Reader settings skipped. This Codex version does not expose $name."
            return
        }
        if ($line -match '\sfalse\s*$') { $pending += $name }
    }
    return @{ Pending = $pending }
}

function Add-GlobalRule {
    $file = Join-Path $codexRoot 'AGENTS.md'
    $override = Join-Path $codexRoot 'AGENTS.override.md'
    if ([IO.File]::Exists($override) -and [IO.File]::ReadAllText($override, $utf8).Trim()) {
        $file = $override
    }
    $hadFile = [IO.File]::Exists($file)
    $old = if ($hadFile) { [IO.File]::ReadAllText($file, $utf8) } else { '' }
    $routing = ($rule -split "`n`n")[1]
    if ($old -match '(?im)^## Smart Next Steps[ \t]*\r?$' -or $old.Contains($routing)) {
        Write-Output "Preserved existing Smart Next Steps instructions in $file"
        return
    }
    $separator = if ($old.Length) { "`n`n" } else { '' }
    $new = $old + $separator + $rule + "`n"
    $temp = Join-Path $codexRoot ("agents-" + [guid]::NewGuid() + '.tmp')
    try {
        [IO.File]::WriteAllText($temp, $new, $utf8)
        if ($hadFile) {
            if ([IO.File]::ReadAllText($file, $utf8) -cne $old) { throw "Concurrent edit to $file" }
            [IO.File]::Replace($temp, $file, "$file.before-smart-next-$backupId")
        } else {
            [IO.File]::Move($temp, $file)
        }
        Write-Output "Enabled global routing in $file"
    } finally {
        if ([IO.File]::Exists($temp)) { [IO.File]::Delete($temp) }
    }
}

foreach ($relative in 'SKILL.md', 'agents/openai.yaml', 'references/design-notes.md') {
    if (![IO.File]::Exists((Join-Path $source $relative))) { throw "Missing packaged file: $relative" }
}
$cli = Find-CodexCommand
[IO.Directory]::CreateDirectory($codexRoot) | Out-Null
$lockPath = Join-Path $codexRoot '.smart-next-steps-install.lock'
$lock = [IO.FileStream]::new($lockPath, 'OpenOrCreate', 'ReadWrite', 'None', 4096, [IO.FileOptions]::DeleteOnClose)
try {
    $backupId = [guid]::NewGuid().ToString('N')
    $readerState = Get-ReaderChanges
    $changes = $readerState.Pending
    $existing = @(@($destination, $shared) | Where-Object { Test-Path -LiteralPath $_ })
    if ($existing.Count -gt 1) { throw "Multiple installations found: $existing" }
    if ($existing.Count) {
        $entry = Join-Path $existing[0] 'SKILL.md'
        if (![IO.File]::Exists($entry) -or [IO.File]::ReadAllText($entry, $utf8) -notmatch '(?m)^name: smart-next-steps\s*$') {
            throw "Inspect the existing installation at $($existing[0]) before retrying."
        }
        Write-Output "Preserved existing skill at $($existing[0])"
    } else {
        $stage = Join-Path $codexRoot "smart-next-stage-$backupId"
        [IO.Directory]::CreateDirectory($skillRoot) | Out-Null
        Copy-Item -LiteralPath $source -Destination $stage -Recurse
        [IO.Directory]::Move($stage, $destination)
        Write-Output "Installed $destination"
    }
    $config = Join-Path $codexRoot 'config.toml'
    if ($changes.Count -and [IO.File]::Exists($config)) {
        [IO.File]::Copy($config, "$config.before-smart-next-$backupId")
    }
    foreach ($feature in $changes) {
        & $cli features enable $feature
        if ($LASTEXITCODE -ne 0) { throw "Failed enabling $feature. Fix the CLI error and rerun install.ps1." }
    }
    if ($changes.Count) {
        $readerState = Get-ReaderChanges
        if (!$readerState -or $readerState.Pending.Count) { throw 'Codex did not apply the reader settings.' }
    }
    Add-GlobalRule
    if ($readerState) { Write-Output 'Reader settings verified.' }
    Write-Output 'Start a new Codex chat.'
} finally {
    $lock.Dispose()
}
