# Configuration Guide (`Firemin.ini`)

> **Important:** This guide lists every key Firemin reads or writes, where the file lives, and which values actually do something.

## 1. Where the Ini Lives

`_SetWorkingDirectories()` (`Firemin.au3:907`) decides before anything else is read:

### Step 1 — Look next to the exe

Reads `Firemin.ini` in the exe folder.

### Step 2 — Explicit AppData mode

If it contains `PortableEdition=0`, uses `%APPDATA%\Rizonesoft\Firemin\Firemin.ini`.

### Step 3 — Try portable mode

Otherwise tries to write `PortableEdition=1` next to the exe:

- success: **portable mode**, the ini stays next to the exe;
- failure (folder not writable, such as `Program Files`): creates the AppData folder and uses the ini there, with `PortableEdition=0`.

| Exe location | Ini location |
|---|---|
| any user-writable folder (`build/`, Downloads, ...) | next to the exe |
| `C:\Program Files\Rizonesoft\Firemin` (installed) | `%APPDATA%\Rizonesoft\Firemin\Firemin.ini` |

## 2. `[Firemin]` Section

| Key | Default | Values | Read by | Written by |
|---|---|---|---|---|
| `PortableEdition` | `1` | `0` AppData, `1` portable | startup | startup |
| `FirstRun` | `1` | `1` opens the window on first start | `_StartCore` | `_StartCore` (writes `0`) |
| `CheckForUpdates` | `4` | `4` check at startup, `1` don't | `_LoadConfiguration`, Update | Update window checkbox |
| `Language` | `en` | file name in `Language/` | startup, Preferences | Preferences > Language |
| `BrowserPath` | `%ProgramFiles%\Mozilla Firefox\firefox.exe` | path to the browser exe | `_LoadConfiguration` | main window Save |
| `BoostEnabled` | `1` | "Reduce memory every" checkbox | same | same |
| `Boost` | `500` | interval in ms | same | same |
| `LimitEnabled` | `1` | "Only reduce memory if usage is over" checkbox | same | same |
| `ReduceLimit` | `10` | limit in MB | same | same |
| `StartBrowser` | `0` | launch the browser with Firemin | same | same |
| `EnableExtendedProcs` | `1` | "Enable extended processes" checkbox | same | same |
| `ExtendedProcs` | `plugin-container.exe` | comma-separated names | same, Preferences | Preferences > General |
| `ShowNotifications` | `1` | balloon when the window closes | same | Preferences > General |
| `ProcessPriority` | `3` | `0` Low, `1` Below Normal, `2` Normal, `3` Above Normal, `4` High, `5` Realtime | same | Preferences > Performance |
| `SaveRealtime` | `0` | allows saving `5` (Realtime) | same | Preferences > Performance |
| `ReduceMemory` | `1` | "Reduce memory on low memory systems" (**no effect**, see [memory-reduction.md](memory-reduction.md#9-low-memory-reduction-disabled)) | same | Preferences > Performance |
| `ReduceEveryMill` | `300` | low-memory interval (no effect) | same | — |
| `MinSysMemoryPerc` | `80` | low-memory RAM threshold in % (no effect) | same | — |

Main window list values:

- **Interval:** 500, 1000, 2000 ... 10000, 15000, 30000, 45000, 60000, 300000, 600000, 900000, 1800000, 2700000, 3600000, 7200000 ms
- **Limit:** 50, 100, 200 ... 1000, 1200 ... 2000, 2300 ... 5000 MB

Both lists are editable combos: any typed number is accepted.

> [!NOTE]
> The globals at the top of the file set `Boost` to 1000 and `ReduceLimit` to 200, but `_LoadConfiguration` overrides them with its own `IniRead` defaults (500 and 10). The table shows the values that apply.

## 3. `[Safemode]` Section

Argument passed to the browser by **Run <browser> in Safemode** in the tray. The key is the exe name:

```ini
[Safemode]
firefox.exe=-safe-mode
waterfox.exe=-safe-mode
chrome.exe=--disable-extensions
msedge.exe=-inprivate
```

With no entry for the selected browser, the tray item is disabled. For LibreWolf, add `librewolf.exe=-safe-mode`.

## 4. `[Incognito]` Section

Present in the example ini (`firefox.exe=-private-window`, `chrome.exe=-incognito`, ...), but **no code in this build reads it**.

## 5. `[Donate]` Section

| Key | Default | Meaning |
|---|---|---|
| `DonateName` | `Unknown` | computer name the last time the Donate window was shown |
| `DonateBuild` | `13` | build the last time the Donate window was shown |

On exit, if `DonateName` differs from the computer name **or** `DonateBuild` differs from the current build, Firemin writes both new values and shows the Donate window. In practice it appears once per build per computer.

## 6. Example Ini

`src/Firemin.ini` is the ini the author committed. It holds the author's browser path and computer name. The program does not need it: it creates its own ini on first run.
