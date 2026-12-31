<#
.SYNOPSIS
    Public repository audit (PowerShell twin of public_repo_audit.py).

.DESCRIPTION
    Scans the repository for forbidden files, hardcoded secrets and personal
    data, using the shared rules in scripts/audit_rules.json.

    Exits with code 0 when clean and 1 when a blocking problem is found.
#>

[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot  = Split-Path -Parent $ScriptDir
$RulesPath = Join-Path $ScriptDir 'audit_rules.json'

function Get-AuditRules {
    return Get-Content -Path $RulesPath -Raw | ConvertFrom-Json
}

function Get-RelativePath {
    param([string]$FullPath)
    $relative = $FullPath.Substring($RepoRoot.Length).TrimStart('\', '/')
    return $relative -replace '\\', '/'
}

function Get-AuditFiles {
    param($Rules)

    $excludeDirs = @($Rules.exclude_dirs)
    $excludeFiles = @($Rules.exclude_files)

    Get-ChildItem -Path $RepoRoot -Recurse -File | Where-Object {
        $rel = Get-RelativePath $_.FullName
        $parts = $rel -split '/'
        $inExcludedDir = $false
        foreach ($p in $parts) {
            if ($excludeDirs -contains $p) { $inExcludedDir = $true; break }
        }
        (-not $inExcludedDir) -and ($excludeFiles -notcontains $rel)
    }
}

function Test-ForbiddenFiles {
    param($Rules, $Files)

    $problems = @()
    foreach ($file in $Files) {
        $rel = Get-RelativePath $file.FullName
        foreach ($pattern in $Rules.forbidden_files) {
            if (($file.Name -like $pattern) -or ($rel -like $pattern)) {
                $problems += "Forbidden file present: $rel (matched '$pattern')"
                break
            }
        }
    }
    return $problems
}

function Get-ContentFindings {
    param($Rules, $Files)

    $secrets = @()
    $pii = @()

    foreach ($file in $Files) {
        try {
            $text = Get-Content -Path $file.FullName -Raw -ErrorAction Stop
        } catch {
            continue
        }
        if ($null -eq $text) { continue }
        $rel = Get-RelativePath $file.FullName

        foreach ($rule in $Rules.secret_patterns) {
            if ([regex]::IsMatch($text, $rule.pattern)) {
                $secrets += "Possible secret ($($rule.name)) in $rel"
            }
        }

        foreach ($rule in $Rules.pii_patterns) {
            foreach ($match in [regex]::Matches($text, $rule.pattern)) {
                $value = $match.Value
                $allowed = $false
                foreach ($a in $Rules.pii_allowlist) {
                    if ($value -like "*$a*") { $allowed = $true; break }
                }
                if (-not $allowed) {
                    $pii += "Possible personal data ($($rule.name)) in $rel -> $value"
                }
            }
        }
    }

    return [pscustomobject]@{ Secrets = $secrets; Pii = $pii }
}

$rules = Get-AuditRules

Write-Output '=== Public repo audit ==='
Write-Output "Repository: $RepoRoot"
Write-Output ''

$files     = Get-AuditFiles -Rules $rules
$forbidden = Test-ForbiddenFiles -Rules $rules -Files $files
$findings  = Get-ContentFindings -Rules $rules -Files $files

$blocking = @($forbidden) + @($findings.Secrets)

if ($forbidden.Count -gt 0) {
    Write-Output '[FAIL] Forbidden files:'
    $forbidden | ForEach-Object { Write-Output "  - $_" }
    Write-Output ''
}

if ($findings.Secrets.Count -gt 0) {
    Write-Output '[FAIL] Hardcoded secrets:'
    $findings.Secrets | ForEach-Object { Write-Output "  - $_" }
    Write-Output ''
}

if ($findings.Pii.Count -gt 0) {
    Write-Output '[WARN] Personal data (review, not blocking):'
    $findings.Pii | ForEach-Object { Write-Output "  - $_" }
    Write-Output ''
}

if ($blocking.Count -gt 0) {
    Write-Output "Audit FAILED: $($blocking.Count) blocking issue(s) found."
    exit 1
}

Write-Output 'Audit passed: no forbidden files or secrets found.'
exit 0
