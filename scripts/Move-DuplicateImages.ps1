# Move-DuplicateImages.ps1
# Scans a directory for image files, computes SHA256 hashes, and moves duplicates to a 'Duplicate' folder.
# Keeps one master copy of each unique image.
# Usage: powershell -ExecutionPolicy Bypass -File scripts/Move-DuplicateImages.ps1

$BaseDir = Join-Path -Path $PSScriptRoot -ChildPath "..\\EDOK_NUI\\FOR TEST In EDOK_NUI"
$DupDir = Join-Path -Path $PSScriptRoot -ChildPath "..\\EDOK_NUI\\Duplicate"

# Ensure duplicate folder exists
if (-not (Test-Path -Path $DupDir)) {
    New-Item -ItemType Directory -Path $DupDir | Out-Null
    Write-Host "Created Duplicate folder: $DupDir"
}

# Supported image extensions
$ImageExt = @('.jpg', '.jpeg', '.png', '.bmp', '.gif')

# Gather all image files
$files = Get-ChildItem -Path $BaseDir -Recurse -File | Where-Object { $ImageExt -contains $_.Extension.ToLower() }
Write-Host "Scanning $($files.Count) image(s) in $BaseDir"

# Build a hash table: hash -> list of files with that hash
$hashMap = @{}
foreach ($file in $files) {
    try {
        $hash = (Get-FileHash -Path $file.FullName -Algorithm SHA256).Hash
        if (-not $hashMap.ContainsKey($hash)) {
            $hashMap[$hash] = @()
        }
        $hashMap[$hash] += $file
    } catch {
        Write-Error "Error processing $($file.FullName): $_"
    }
}

$moved = 0
foreach ($hash in $hashMap.Keys) {
    $list = $hashMap[$hash]
    if ($list.Count -gt 1) {
        # Keep the first file as master, move the rest
        $master = $list[0]
        $duplicates = $list[1..($list.Count-1)]
        foreach ($dup in $duplicates) {
            $dest = Join-Path -Path $DupDir -ChildPath $dup.Name
            Move-Item -Path $dup.FullName -Destination $dest -Force
            $moved++
            Write-Host "Moved duplicate: $($dup.FullName) -> $dest (master: $($master.FullName))"
        }
    }
}
Write-Host "Done. $moved duplicate file(s) moved to $DupDir."
