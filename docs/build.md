# Build & Verification Guide

> **Important:** This guide covers building `src/` into a working `Firemin.exe` with `build.ps1`, and checking the result against the official binary.

## 1. Prerequisites

| Tool | Version | Used for |
|---|---|---|
| Windows | 10 or 11, x64 | |
| [AutoIt](https://www.autoitscript.com/site/autoit/downloads/) | **3.3.16.1** | `Aut2Exe`. Other versions compile, but produce a different script |
| PowerShell | 5.1 (built into Windows) | `build.ps1`, `tools/embed-icons.ps1` |
| Python | 3.x | Only for verification (`tools/au3extract.py`) |

`build.ps1` looks for AutoIt in `C:\Program Files (x86)\AutoIt3`. Pass `-AutoIt <folder>` for any other location.

## 2. Building

```powershell
.\build.ps1
.\build.ps1 -AutoIt "D:\AutoIt3"
```

Output:

```text
build/
├── Firemin.exe
├── Language/           # 19 language files
├── Processing/         # .ani animations
└── Docs/               # Changes.txt, License.txt, Readme.txt
```

The source was written for **AutoIt3Wrapper** (part of SciTE4AutoIt3), which reads the `#AutoIt3Wrapper_*` directives at the top of `Firemin.au3`. `Aut2Exe` alone ignores them. `build.ps1` does the wrapper's job in three steps.

### Step 1 — Aut2Exe with the version resource

```text
Aut2exe_x64.exe /in src\Firemin.au3 /out build\Firemin.exe /x64 /nopack /comp 4
    /icon src\Resources\Icons\Firemin.ico
    /fileversion 11.8.3.8520 /productversion 11.0.0.0
    /companyname Rizonesoft /productname Firemin /filedescription Firemin /comments Firemin
    /legalcopyright "© 2023 Rizonesoft" /execlevel asinvoker
```

> [!WARNING]
> The version resource is not cosmetic. The program reads its own file version to build the window title (`Firemin 11 : Build 8520 : 64-Bit`), which is also the single-instance key, to show the version in About and the tray menu, to compare against the update server, and to decide when to show the Donate window. Without these switches Aut2Exe writes its own default version and all of those come out wrong.

### Step 2 — Icons `201`–`272`

```powershell
.\tools\embed-icons.ps1 src\Firemin.au3 build\Firemin.exe
```

Reads the 72 `#AutoIt3Wrapper_Res_Icon_Add=` lines in order and writes each `.ico` as `RT_GROUP_ICON` `201`, `202`, ... `272`. Images go into `RT_ICON` starting at ID `1000`, clear of the IDs Aut2Exe already used for icon group `99`. Language `2057`, from `#AutoIt3Wrapper_Res_Language=2057`.

Without these icons the menus, language flags, priority battery and About buttons are blank.

### Step 3 — Companion folders

`src/data/Language`, `Processing` and `Docs` are copied next to the exe.

## 3. Verifying Against the Official Binary

### Step 1 — Extract the `SCRIPT` resource

```powershell
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Rc {
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode)] static extern IntPtr LoadLibraryEx(string f,IntPtr h,uint fl);
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode)] static extern IntPtr FindResource(IntPtr h,string n,IntPtr t);
 [DllImport("kernel32.dll")] static extern IntPtr LoadResource(IntPtr h,IntPtr r);
 [DllImport("kernel32.dll")] static extern IntPtr LockResource(IntPtr r);
 [DllImport("kernel32.dll")] static extern uint SizeofResource(IntPtr h,IntPtr r);
 public static byte[] Script(string f){ IntPtr h=LoadLibraryEx(f,IntPtr.Zero,0x22); IntPtr r=FindResource(h,"SCRIPT",(IntPtr)10);
  byte[] b=new byte[SizeofResource(h,r)]; Marshal.Copy(LockResource(LoadResource(h,r)),b,0,b.Length); return b; }
}
'@
New-Item -ItemType Directory verify\build, verify\official -Force | Out-Null
[IO.File]::WriteAllBytes("$PWD\verify\build\SCRIPT", [Rc]::Script("$PWD\build\Firemin.exe"))
[IO.File]::WriteAllBytes("$PWD\verify\official\SCRIPT", [Rc]::Script('C:\Program Files\Rizonesoft\Firemin\Firemin.exe'))
```

> [!NOTE]
> `LoadLibraryEx` with flag `0x22` maps the exe as data only. Nothing from either program runs.

### Step 2 — Decrypt and decompress

```powershell
python -I tools\au3extract.py verify\build\SCRIPT verify\build
python -I tools\au3extract.py verify\official\SCRIPT verify\official
```

### Step 3 — Compare

```powershell
Get-FileHash verify\build\script.bin, verify\official\script.bin
```

Both must be `73F974F72C236FDD4C1392ED4AA67479F744A78C68FB0CA43884A0133052A432`.

Result measured on 2026-12-13:

| Item | Build | Official |
|---|---|---|
| Decompressed script | 2,819,145 bytes | 2,819,145 bytes |
| Script SHA-256 | `73F974F7…2A432` | `73F974F7…2A432` |
| Icon group `99` | 7 images, identical | 7 images |
| Icon groups `201`–`272` | 0 differences in image data | |
| Version fields | `11.8.3.8520` · `11.0.0.0` · Rizonesoft · Firemin · © 2023 Rizonesoft | identical |

## 4. Differences From the Official Executable

| Item | Official | This build |
|---|---|---|
| Authenticode | Signed, "Open Source Developer, Derick Payne" (Certum) | Unsigned |
| Manifest | AutoIt3Wrapper manifest with compatibility section (Vista to Windows 10) | Aut2Exe default manifest, `asInvoker` |
| Extra version fields | `HomePage`, `AutoItVersion` | Not written (Aut2Exe has no custom fields). The program never reads them |

## 5. Running Without Compiling

Not supported. When `@Compiled` is false, `_SetResources` builds icon paths from `$g_sThemesDir`, and that variable is never declared anywhere in `src/`. Running `Firemin.au3` directly with `AutoIt3_x64.exe` should stop there with an undeclared-variable error (from the source, not tested). Compile with `build.ps1` instead.