param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('review', 'implement')]
    [string]$Mode,
    [Parameter(Mandatory = $true)]
    [string]$Model,
    [ValidateSet('low', 'medium', 'high', 'xhigh', 'max')]
    [string]$Effort = 'high',
    [Parameter(Mandatory = $true)]
    [string]$ProjectRoot,
    [Parameter(Mandatory = $true)]
    [string]$PromptFile,
    [Parameter(Mandatory = $true)]
    [string]$OutputFile,
    [ValidateRange(1, 200)]
    [int]$MaxTurns = 12,
    [ValidateRange(0.01, 10000)]
    [double]$MaxBudgetUsd,
    [switch]$DryRun
)

$resolvedRoot = [System.IO.Path]::GetFullPath($ProjectRoot)
$resolvedPrompt = [System.IO.Path]::GetFullPath($PromptFile)
$resolvedOutput = [System.IO.Path]::GetFullPath($OutputFile)

function Test-WithinRoot {
    param([string]$Root, [string]$Candidate)
    $relative = [System.IO.Path]::GetRelativePath($Root, $Candidate)
    return -not [System.IO.Path]::IsPathRooted($relative) -and
        $relative -ne '..' -and
        -not $relative.StartsWith('..' + [System.IO.Path]::DirectorySeparatorChar)
}

if (-not (Test-Path -LiteralPath $resolvedRoot -PathType Container)) {
    throw "ProjectRoot does not exist or is not a directory: $resolvedRoot"
}
if (-not (Test-Path -LiteralPath $resolvedPrompt -PathType Leaf)) {
    throw "PromptFile does not exist: $resolvedPrompt"
}
if (-not (Test-WithinRoot -Root $resolvedRoot -Candidate $resolvedPrompt)) {
    throw "PromptFile must be inside ProjectRoot: $resolvedPrompt"
}
if (-not (Test-WithinRoot -Root $resolvedRoot -Candidate $resolvedOutput)) {
    throw "OutputFile must be inside ProjectRoot: $resolvedOutput"
}

$claude = Get-Command claude -ErrorAction Stop
$prompt = [System.IO.File]::ReadAllText($resolvedPrompt)
$outputDir = [System.IO.Path]::GetDirectoryName($resolvedOutput)
[System.IO.Directory]::CreateDirectory($outputDir) | Out-Null

$arguments = @(
    '--print', '--bare', '--no-session-persistence',
    '--output-format', 'json', '--model', $Model,
    '--effort', $Effort,
    '--max-turns', $MaxTurns.ToString([System.Globalization.CultureInfo]::InvariantCulture)
)

if ($Mode -eq 'review') {
    $arguments += @('--permission-mode', 'plan', '--tools', 'Read,Glob,Grep')
} else {
    $arguments += @('--permission-mode', 'acceptEdits', '--tools', 'default')
}

if ($PSBoundParameters.ContainsKey('MaxBudgetUsd')) {
    $arguments += @('--max-budget-usd', $MaxBudgetUsd.ToString([System.Globalization.CultureInfo]::InvariantCulture))
}

if ($DryRun) {
    [pscustomobject]@{
        executable = $claude.Source
        working_directory = $resolvedRoot
        mode = $Mode
        model = $Model
        effort = $Effort
        arguments = $arguments
        prompt_file = $resolvedPrompt
        output_file = $resolvedOutput
    } | ConvertTo-Json -Depth 4
    exit 0
}

Push-Location -LiteralPath $resolvedRoot
try {
    $result = & $claude.Source @arguments $prompt
    $exitCode = $LASTEXITCODE
} finally {
    Pop-Location
}

if ($exitCode -ne 0) {
    throw "Claude CLI exited with code $exitCode"
}

$raw = $result -join [Environment]::NewLine
[System.IO.File]::WriteAllText($resolvedOutput, $raw, [System.Text.UTF8Encoding]::new($false))
Write-Output $resolvedOutput
