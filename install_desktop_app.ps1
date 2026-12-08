# Installs Desktop & Start Menu shortcuts using Unicode IShellLinkW (100% Thai-path safe)
$ErrorActionPreference = 'Stop'

$AppDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VbsPath = Join-Path $AppDir 'Digital_Evidence_App.vbs'
$IconPath = Join-Path $AppDir 'app_icon.ico'

if (-not (Test-Path $VbsPath)) { throw "Missing $VbsPath" }

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
using System.Text;

public static class UnicodeShortcutHelper {
    [ComImport, Guid("00021401-0000-0000-C000-000000000046")]
    private class ShellLink {}

    [ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("000214F9-0000-0000-C000-000000000046")]
    private interface IShellLinkW {
        void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszFile, int cch, IntPtr pfd, uint fFlags);
        void GetIDList(out IntPtr ppidl);
        void SetIDList(IntPtr pidl);
        void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszName, int cch);
        void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string pszName);
        void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszDir, int cch);
        void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string pszDir);
        void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszArgs, int cch);
        void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string pszArgs);
        void GetHotkey(out ushort pwHotkey);
        void SetHotkey(ushort wHotkey);
        void GetShowCmd(out int piShowCmd);
        void SetShowCmd(int iShowCmd);
        void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszIconPath, int cch, out int piIcon);
        void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string pszIconPath, int iIcon);
        void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string pszPathRel, uint dwReserved);
        void Resolve(IntPtr hwnd, uint fFlags);
        void SetPath([MarshalAs(UnmanagedType.LPWStr)] string pszFile);
    }

    [ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("0000010b-0000-0000-C000-000000000046")]
    private interface IPersistFile {
        void GetClassID(out Guid pClassID);
        [PreserveSig] int IsDirty();
        void Load([MarshalAs(UnmanagedType.LPWStr)] string pszFileName, uint dwMode);
        void Save([MarshalAs(UnmanagedType.LPWStr)] string pszFileName, [MarshalAs(UnmanagedType.Bool)] bool fRemember);
        void SaveCompleted([MarshalAs(UnmanagedType.LPWStr)] string pszFileName);
        void GetCurFile([MarshalAs(UnmanagedType.LPWStr)] out string ppszFileName);
    }

    public static void Create(string lnkPath, string targetPath, string args, string workDir, string iconPath, string desc) {
        var link = (IShellLinkW)new ShellLink();
        link.SetPath(targetPath);
        link.SetArguments(args);
        link.SetWorkingDirectory(workDir);
        if (!string.IsNullOrEmpty(iconPath)) link.SetIconLocation(iconPath, 0);
        if (!string.IsNullOrEmpty(desc)) link.SetDescription(desc);
        ((IPersistFile)link).Save(lnkPath, true);
    }

    public static string Inspect(string lnkPath) {
        var link = (IShellLinkW)new ShellLink();
        ((IPersistFile)link).Load(lnkPath, 0);
        var target = new StringBuilder(520);
        var args = new StringBuilder(520);
        var wd = new StringBuilder(520);
        var icon = new StringBuilder(520);
        int idx;
        link.GetPath(target, target.Capacity, IntPtr.Zero, 0);
        link.GetArguments(args, args.Capacity);
        link.GetWorkingDirectory(wd, wd.Capacity);
        link.GetIconLocation(icon, icon.Capacity, out idx);
        return string.Format("Target={0} | Args={1} | WorkDir={2} | Icon={3},{4}", target, args, wd, icon, idx);
    }
}
"@

$Targets = @(
    (Join-Path ([Environment]::GetFolderPath('Desktop')) 'Digital Evidence Suite.lnk'),
    (Join-Path ([Environment]::GetFolderPath('Programs')) 'Digital Evidence Suite.lnk')
)

$WscriptExe = "$env:WINDIR\System32\wscript.exe"
$ArgsStr = "//B `"$VbsPath`""
$IconArg = if (Test-Path $IconPath) { $IconPath } else { "" }

foreach ($lnkPath in $Targets) {
    $parentDir = Split-Path -Parent $lnkPath
    if (-not (Test-Path $parentDir)) { New-Item -ItemType Directory -Force -Path $parentDir | Out-Null }
    [UnicodeShortcutHelper]::Create($lnkPath, $WscriptExe, $ArgsStr, $AppDir, $IconArg, 'Digital Evidence Suite V.2 (AES-256 Court PDF & Gemini OCR)')
    Write-Output "INSTALLED_SHORTCUT: $lnkPath"
    Write-Output "  -> $([UnicodeShortcutHelper]::Inspect($lnkPath))"
}
