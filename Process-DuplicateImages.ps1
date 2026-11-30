$Base = 'D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI'
$DupDir = Join-Path $Base 'Duplicate'
if (-not (Test-Path $DupDir)) { New-Item -ItemType Directory -Path $DupDir | Out-Null }

$extensions = '.png','.jpg','.jpeg','.bmp','.gif'
$files = Get-ChildItem -Path $Base -Recurse -File | Where-Object { $extensions -contains $_.Extension.ToLower() }

$hashTable = @{}
foreach ($f in $files) {
    $hash = (Get-FileHash -Algorithm SHA256 -Path $f.FullName).Hash
    if (-not $hashTable.ContainsKey($hash)) {
        $hashTable[$hash] = @($f)
    } else {
        $hashTable[$hash] += $f
    }
}

foreach ($hash in $hashTable.Keys) {
    $group = $hashTable[$hash]
    $master = $group[0]
    if ($group.Count -gt 1) {
        foreach ($dup in $group[1..($group.Count-1)]) {
            $rel = $dup.FullName.Substring($Base.Length+1)
            $dest = Join-Path $DupDir $rel
            $destDir = Split-Path $dest -Parent
            if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
            Move-Item -Path $dup.FullName -Destination $dest -Force
        }
    }
}

$folders = @('(root)', 'แชทที่ 1', 'แชทที่ 2', 'แชทที่ 3', 'Done')
$summary = @()
foreach ($fld in $folders) {
    if ($fld -eq '(root)') {
        $path = $Base
    } else {
        $path = Join-Path $Base $fld
    }
    $total = (Get-ChildItem -Path $path -Recurse -File -Include *.png,*.jpg,*.jpeg,*.bmp,*.gif | Measure-Object).Count
    $dupMoved = (Get-ChildItem -Path $DupDir -Recurse -File -Include *.png,*.jpg,*.jpeg,*.bmp,*.gif |
                 Where-Object { $_.FullName -like "*${fld}*" } | Measure-Object).Count
    $remaining = $total - $dupMoved
    $summary += [pscustomobject]@{Folder=$fld; DuplicatesMoved=$dupMoved; RemainingImages=$remaining}
}

$md = "# Duplicate Detection Summary`n`n| Folder | Duplicates Moved | Remaining Images |`n|--------|------------------|------------------|`n"
foreach ($row in $summary) {
    $md += "| $($row.Folder) | $($row.DuplicatesMoved) | $($row.RemainingImages) |`n"
}
$mdPath = Join-Path $Base 'duplicate-report.md'
$md | Set-Content -Path $mdPath -Encoding UTF8
