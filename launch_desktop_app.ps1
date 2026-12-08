# Standalone Solo Windows Desktop App Launcher for Digital Evidence Suite
$ErrorActionPreference = 'Stop'

$AppDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DataRoot = Join-Path $env:LOCALAPPDATA 'DigitalEvidenceSuite'
$ProfileDir = Join-Path $DataRoot 'BrowserProfile'
$LogOut = Join-Path $DataRoot 'server_stdout.log'
$LogErr = Join-Path $DataRoot 'server_stderr.log'
New-Item -ItemType Directory -Force -Path $DataRoot | Out-Null
New-Item -ItemType Directory -Force -Path $ProfileDir | Out-Null

function Test-OurServer {
    param([int]$PortNum)
    try {
        $resp = Invoke-WebRequest -Uri "http://127.0.0.1:$PortNum/api/ai-switch" -UseBasicParsing -TimeoutSec 1
        return ($resp.StatusCode -eq 200 -and $resp.Content -match 'idleTimeoutSeconds')
    } catch {
        return $false
    }
}

function Test-PortFree {
    param([int]$PortNum)
    try {
        $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $PortNum)
        $listener.Start()
        $listener.Stop()
        return $true
    } catch {
        return $false
    }
}

# 1. Reuse existing local instance if running, else grab a free port from 3333..3349
$Port = 3333
$StartedServer = $null
if (Test-OurServer -PortNum $Port) {
    $ActivePort = $Port
} else {
    $ActivePort = $null
    foreach ($cand in 3333..3349) {
        if (Test-OurServer -PortNum $cand) {
            $ActivePort = $cand
            break
        }
        if (Test-PortFree -PortNum $cand) {
            $ActivePort = $cand
            break
        }
    }
    if (-not $ActivePort) {
        [System.Windows.Forms.MessageBox]::Show("No free port available (3333-3349).", "Digital Evidence Suite") | Out-Null
        exit 1
    }

    $env:HOST = '127.0.0.1'
    $env:PORT = [string]$ActivePort
    $env:NODE_ENV = 'production'
    $env:PYTHONIOENCODING = 'utf-8'
    $env:PYTHONUTF8 = '1'

    $NodeBin = (Get-Command node -ErrorAction SilentlyContinue).Source
    if (-not $NodeBin) { $NodeBin = 'C:\Program Files\nodejs\node.exe' }

    $StartedServer = Start-Process -FilePath $NodeBin `
        -ArgumentList 'server.js' `
        -WorkingDirectory $AppDir `
        -WindowStyle Hidden `
        -RedirectStandardOutput $LogOut `
        -RedirectStandardError $LogErr `
        -PassThru

    $ready = $false
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 250
        if (Test-OurServer -PortNum $ActivePort) {
            $ready = $true
            break
        }
    }
    if (-not $ready) {
        if ($StartedServer -and -not $StartedServer.HasExited) {
            Stop-Process -Id $StartedServer.Id -Force -ErrorAction SilentlyContinue
        }
        exit 1
    }
}

# 2. Find Edge or Chrome and open standalone --app window (no browser tabs/URL bar)
$BrowserBin = @(
    'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Google\Chrome\Application\chrome.exe'
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $BrowserBin) {
    Start-Process "http://127.0.0.1:$ActivePort/"
    exit 0
}

try {
    $AppUrl = "http://127.0.0.1:$ActivePort/"
    $BrowserArgs = @(
        "--app=$AppUrl",
        "--user-data-dir=$ProfileDir",
        "--window-size=1440,900",
        "--no-first-run",
        "--disable-extensions"
    )
    $AppWin = Start-Process -FilePath $BrowserBin -ArgumentList $BrowserArgs -PassThru
    if ($AppWin) {
        $AppWin.WaitForExit()
    }
} finally {
    # Cleanly terminate local Node server only if this launcher spawned it
    if ($StartedServer -and -not $StartedServer.HasExited) {
        Stop-Process -Id $StartedServer.Id -Force -ErrorAction SilentlyContinue
    }
}
