param(
    [Parameter(Mandatory = $true)]
    [string]$Model,
    [Parameter(Mandatory = $true)]
    [string]$ProjectRoot,
    [Parameter(Mandatory = $true)]
    [string]$PromptFile,
    [Parameter(Mandatory = $true)]
    [string]$OutputFile,
    [ValidatePattern('^[0-9]+m$')]
    [string]$PrintTimeout = '10m',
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

$prompt = [System.IO.File]::ReadAllText($resolvedPrompt)
$outputDir = [System.IO.Path]::GetDirectoryName($resolvedOutput)
$errorFile = "$resolvedOutput.stderr"

$arguments = @(
    '-p', $prompt,
    '--add-dir', $resolvedRoot,
    '--model', $Model,
    '--output-format=json',
    "--print-timeout=$PrintTimeout"
)

if ($DryRun) {
    [pscustomobject]@{
        executable = 'agy'
        working_directory = $resolvedRoot
        model = $Model
        arguments = $arguments
        prompt_file = $resolvedPrompt
        output_file = $resolvedOutput
        stderr_file = $errorFile
    } | ConvertTo-Json -Depth 4
    exit 0
}

$agy = Get-Command agy -ErrorAction Stop
[System.IO.Directory]::CreateDirectory($outputDir) | Out-Null

$process = Start-Process -FilePath $agy.Source -WorkingDirectory $resolvedRoot -ArgumentList $arguments -NoNewWindow -Wait -PassThru -RedirectStandardOutput $resolvedOutput -RedirectStandardError $errorFile
if ($process.ExitCode -ne 0) {
    throw "Antigravity CLI exited with code $($process.ExitCode). See $errorFile"
}

Write-Output $resolvedOutput
