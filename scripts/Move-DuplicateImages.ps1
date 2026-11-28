# Move-DuplicateImages.ps1
# Scans a directory for image files, computes SHA256 hashes, and moves duplicates to a 'Duplicate' folder.
# Usage: powershell -ExecutionPolicy Bypass -File scripts/Move-DuplicateImages.ps1

$BaseDir = Join-Path -Path $PSScriptRoot -ChildPath "..\EDOK_NUI\FOR TEST In EDOK_NUI"
$DupDir = Join-Path -Path $PSScriptRoot -ChildPath "..\EDOK_NUI\Duplicate"

# Ensure duplicate folder exists
if (-not (Test-Path -Path $DupDir)) {
    New-Item -ItemType Directory -Path $DupDir | Out-Null
    Write-Host "Created Duplicate folder: $DupDir"
}

# Supported image extensions
$ImageExt = @('.jpg', '.jpeg', '.png', '.bmp', '.gif')

$files = Get-ChildItem -Path $BaseDir -Recurse -File | Where-Object { $ImageExt -contains $_.Extension.ToLower() }
Write-Host "Scanning $($files.Count) image(s) in $BaseDir"

$hashMap = @{}
$moved = 0
foreach ($file in $files) {
    try {
        $hash = (Get-FileHash -Path $file.FullName -Algorithm SHA256).Hash
        if ($hashMap.ContainsKey($hash)) {
            $dest = Join-Path -Path $DupDir -ChildPath $file.Name
            Move-Item -Path $file.FullName -Destination $dest -Force
            $moved++
            Write-Host "Moved duplicate: $($file.FullName) -> $dest"
        } else {
            $hashMap[$hash] = $true
        }
    } catch {
        Write-Error "Error processing $($file.FullName): $_"
    }
}
Write-Host "Done. $moved duplicate file(s) moved to $DupDir."