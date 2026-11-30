# watch-incoming.ps1
# Monitors the source folder for new image files, removes duplicates, and runs OCR.

$SourceRoot = Join-Path -Path $PSScriptRoot -ChildPath "..\\EDOK_NUI\\FOR TEST In EDOK_NUI"
$DupScript  = Join-Path -Path $PSScriptRoot -ChildPath "Move-DuplicateImages.ps1"
$OcrScript  = Join-Path -Path $PSScriptRoot -ChildPath "ocr-pipeline.js"
$TokenFile  = Join-Path -Path $PSScriptRoot -ChildPath "..\\config\\token.env"

# Load token into environment
if (Test-Path $TokenFile) {
    Get-Content $TokenFile | ForEach-Object {
        if ($_ -match '^\s*([^#=]+)=([^#]*)$') {
            $key = $matches[1].Trim()
            $val = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($key, $val, 'Process')
        }
    }
    Write-Host "Token loaded from $TokenFile"
} else {
    Write-Warning "Token file not found at $TokenFile. OCR may fail."
}

# Set up watcher
$watcher = New-Object System.IO.FileSystemWatcher
$watcher.Path = $SourceRoot
$watcher.IncludeSubdirectories = $true
$watcher.Filter = "*.*"
$watcher.EnableRaisingEvents = $true

$onCreated = Register-ObjectEvent $watcher Created -Action {
    $path = $Event.SourceEventArgs.FullPath
    $name = $Event.SourceEventArgs.Name
    $extension = [System.IO.Path]::GetExtension($name).ToLower()
    $imageExt = @('.jpg', '.jpeg', '.png', '.bmp', '.gif')
    if ($imageExt -contains $extension) {
        Write-Host "New image detected: $path"
        # Run duplicate removal (keeps master copy)
        & powershell -ExecutionPolicy Bypass -File $using:DupScript -ErrorAction Stop
        # Run OCR on the new/master file (assuming it's the newest master)
        $master = Get-ChildItem -Path $using:SourceRoot -Recurse -File | Where-Object { $imageExt -contains $_.Extension.ToLower() } | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($null -ne $master) {
            Write-Host "Running OCR on $($master.FullName)"
            node $using:OcrScript $master.FullName
        }
    }
}

Write-Host "Watcher started on $SourceRoot. Press Ctrl+C to stop."
while ($true) { Start-Sleep -Seconds 5 }
