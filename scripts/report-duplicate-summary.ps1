// report-duplicate-summary.ps1
# Generate a summary of duplicate detection results.
# Outputs a markdown file `duplicate-summary.md` in the artifacts directory.

$BaseDir = "D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI"
$DupDir = "D:\Project\ชวกม.2\EDOK_NUI\Duplicate"
$LogFile = "C:\Users\EVE\.gemini\antigravity\brain\c8211d09-030e-4b24-8837-3ce9589aa4a6\.system_generated\tasks\task-17040.log"

# Parse moved duplicate entries
$movedCounts = @{}
if (Test-Path $LogFile) {
    Get-Content $LogFile | ForEach-Object {
        if ($_ -match "Moved duplicate: (.+?)\\Done\\(.+?) -") {
            $folder = "Done"
        } elseif ($_ -match "Moved duplicate: (.+?)\\([^\\]+)\\([^\\]+) -") {
            $folder = $Matches[2]
        } else {
            return
        }
        if (-not $movedCounts.ContainsKey($folder)) { $movedCounts[$folder] = 0 }
        $movedCounts[$folder] += 1
    }
}

# Count remaining image files per folder
$remainingCounts = @{}
Get-ChildItem -Path $BaseDir -Recurse -File | Where-Object { @('.jpg', '.jpeg', '.png', '.bmp', '.gif') -contains $_.Extension.ToLower() } | ForEach-Object {
    $relative = Resolve-Path $_.FullName -Relative -RelativeBase $BaseDir
    $parts = $relative -split "\\"
    $folder = if ($parts.Count -gt 1) { $parts[0] } else { "(root)" }
    if (-not $remainingCounts.ContainsKey($folder)) { $remainingCounts[$folder] = 0 }
    $remainingCounts[$folder] += 1
}

# Build markdown report
$reportLines = @()
$reportLines += "# Duplicate Detection Summary"
$reportLines += ""
$reportLines += "| Folder | Duplicates Moved | Remaining Images |"
$reportLines += "|--------|------------------|------------------|"
$allFolders = @($movedCounts.Keys + $remainingCounts.Keys) | Sort-Object -Unique
foreach ($f in $allFolders) {
    $moved = if ($movedCounts.ContainsKey($f)) { $movedCounts[$f] } else { 0 }
    $remain = if ($remainingCounts.ContainsKey($f)) { $remainingCounts[$f] } else { 0 }
    $reportLines += "| $f | $moved | $remain |"
}

$reportPath = "C:\Users\EVE\.gemini\antigravity\brain\c8211d09-030e-4b24-8837-3ce9589aa4a6\duplicate-summary.md"
Set-Content -Path $reportPath -Value ($reportLines -join "`r`n")

Write-Host "Report generated at $reportPath"
