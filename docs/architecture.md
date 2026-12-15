# Architecture Guide

> **Important:** This guide describes how the program in `src/` is organised and the order in which it runs. Line numbers refer to `src/Firemin.au3`.

## 1. Source Files

```text
src/
├── Firemin.au3             # globals, startup, tray, main window, reduction core, Preferences
├── Firemin.ini             # example ini left by the author
├── Includes/
│   ├── About.au3           # About window: links, credits, disk and RAM bars
│   ├── Donate.au3          # Donate window shown on exit
│   ├── Update.au3          # update check (_SoftwareUpdateCheck)
│   ├── Localization.au3    # loads strings from Language/<code>.ini, with a cache
│   ├── GuiMenuEx.au3       # owner-drawn menus with icons (WM_DRAWITEM, WM_MEASUREITEM)
│   ├── Versioning.au3      # window title, program and Windows version
│   ├── AutoIt3Script.au3   # reads directives and architecture of the script itself
│   ├── Icons.au3           # icon loading and drawing
│   ├── ImageListEx.au3     # image list helpers
│   ├── ProgressBar.au3     # coloured bars in About
│   ├── Link.au3            # _Link_Split: splits "url|text"
│   ├── StringEx.au3        # string helpers
│   └── WinEx.au3           # window position helpers
├── Resources/Icons/        # 95 .ico files; 73 are embedded (group 99 and 201-272)
└── data/
    ├── Language/           # 19 languages
    ├── Processing/         # .ani animations (update globe)
    └── Docs/               # Changes, License, Readme shipped with the program
```

The program runs in AutoIt event mode (`GUIOnEventMode` and `TrayOnEventMode`): every button and menu item calls a function, and the main loop only sleeps.

## 2. Startup Order

| # | Step | Where |
|---|---|---|
| 1 | AutoIt options (`Opt`) and `#include`s | top of file |
| 2 | Globals: names, links, paths, default settings, icon IDs, window size 500×560 | lines 258–440 |
| 3 | `_SetWorkingDirectories()` picks the ini location (see [configuration.md](configuration.md#1-where-the-ini-lives)) | line 323 |
| 4 | Language: reads `Language` from the ini and builds the path to `Language/<code>.ini` | lines 326–329 |
| 5 | `_GUIGetTitle()` builds the window title from the exe's own version: `Firemin 11 : Build 8520 : 64-Bit`. When elevated it gets the prefix `Administrator ~ ` | line 374 |
| 6 | **Single instance:** `_Singleton($g_sProgramTitle, 1)`. If a Firemin with the same title exists, shows "Another occurrence of Firemin is already running" and closes its own process | line 444 |
| 7 | **Compatibility:** Windows 2000, XPe and 2003 get a message and exit. A 32-bit exe on 64-bit Windows starts `Firemin_X64.exe` next to it, or offers the download | lines 450–482 |
| 8 | `_LoadConfiguration()`: reads the ini, loads the browser, applies the priority | line 486 |
| 9 | `OnAutoItExitRegister("_TerminateProgram")`, menu/custom/About strings, `_SetResources()`, `_SetHotKeys()` (Shift+Alt+F4 closes) | lines 492–498 |
| 10 | `_StartCore()`: tray, reduction timer, main loop | line 499 |

## 3. Tray and Main Loop

`_StartCore()` (line 511) builds the tray menu:

```text
About Firemin 11.8.3.8520
─────────────────────────
Open Firemin                    # default item (bold)
Extended Processes              # opens Preferences
─────────────────────────
Run <browser>
Run <browser> in Safemode       # disabled when [Safemode] has no entry for the browser
─────────────────────────
Close
```

- Left-click on the icon opens the main window (`TRAY_EVENT_PRIMARYDOWN`).
- `TraySetClick(8)`: the menu opens on right-click.
- With `StartBrowser=1`, the browser is launched.
- **`AdlibRegister("_ClearProcessesWorkingSet", Boost)`**: the core of the program. See [memory-reduction.md](memory-reduction.md).
- On first run (`FirstRun=1`) it writes `FirstRun=0` and opens the main window.
- With `CheckForUpdates=4`, it checks for updates at startup.
- Main loop: `While 1 / Sleep(55) / WEnd`.

## 4. Timers

| Function | Interval | Active | Purpose |
|---|---|---|---|
| `_ClearProcessesWorkingSet` | `Boost` ms (default 500) | always, from startup | measure and reduce the browser and extended processes |
| `_OnIconsHover` | 65 ms | main window open | swaps the fox icon (`99` → `201`) on hover |
| `__CheckExtendedProcsChange` | 800 ms | Preferences open | enables Save when the extended list changes |
| `__About_OnIconsHover` | 50 ms | About open | icon hover effect |
| `__About_SetMemoryStats` | 5000 ms | About open | RAM bar |
| `__About_SetDriveSpaceStats` | 3000 ms | About open | disk bar |
| `__Donate_OnIconsHover` | 80 ms | Donate open | PayPal button hover |
| `_ReduceMemory` | — | **never**: both registrations are commented out (lines 547, 562) | would trim Firemin itself under high RAM load |

Changing the interval in the main window restarts the timer immediately (`_SetBoost`).

## 5. Windows

| Window | Function | File |
|---|---|---|
| Main | `_StartCoreGui` | `Firemin.au3:575` |
| Preferences | `_ShowPreferencesDlg` | `Firemin.au3:1402` |
| About | `_About_ShowDialog` | `Includes/About.au3` |
| Donate | `_Donate_ShowDialog` | `Includes/Donate.au3` |
| Update | `_SoftwareUpdateCheck` | `Includes/Update.au3` |

Closing the main window (X or Cancel) does **not** exit. `_CloseCoreGui` destroys the window, shows the "Firemin is still running!" balloon when notifications are on, reloads the configuration, and Firemin stays in the tray.

Layout, IDs and strings are in [interface.md](interface.md).

## 6. Shutdown

`_ShutdownProgram` (line 1163) runs from File > Close, the tray Close item and Shift+Alt+F4:

1. Unregisters the timers.
2. If the computer name or the build differs from `[Donate]` in the ini, writes the new values and opens the **Donate** window. The program exits when it closes.
3. Otherwise hides the tray icon and exits.

On exit `_TerminateProgram` runs, registered with `OnAutoItExitRegister`:

```autoit
Local $iPID = ProcessExists(@ScriptName)
If $iPID Then ProcessClose($iPID)
```

> [!WARNING]
> `ProcessExists` returns the **first** process named `Firemin.exe`, which can be another copy of Firemin. See [source-findings.md](source-findings.md#6-exiting-can-close-another-firemin).

## 7. Localization

`Localization.au3` has one function per section of the language file (`_Localization_Menus`, `_Localization_Custom`, `_Localization_Preferences`, ...). Each fills a global array (`$g_aLangMenus`, `$g_aLangCustom`, ...) through `_Localization_Load(section, key, default)`, which:

- returns the cached string when the key was already loaded;
- otherwise calls `IniRead` on the language file, with the English text as the default;
- replaces variables such as `%{Program.Name}` and `%{Company.Name}`;
- prefixes a space to keys that start with `Checkbox`.

Changing the language in Preferences writes `Language=<code>` and asks to restart the program.

## 8. Update Check

`_SoftwareUpdateCheck` (`Includes/Update.au3`):

1. Downloads `https://cdn2.rizonesoft.com/update/Firemin.ru` to a temp file in the background.
2. Compares `[Update] LatestBuild` with the exe's build (`8520`).
3. Shows one of three windows: **Update available** (button to `UpdateURL`), **Congratulations!** (already latest) or **Something went wrong!** (no answer).

At startup it only checks when `CheckForUpdates=4`. From the Help menu it always checks, showing `Processing/64/Globe.ani` in place of the fox. On 2026-12-13 the server answered `LatestBuild=8520`.
