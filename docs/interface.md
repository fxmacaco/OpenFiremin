# Interface Reference Guide

> **Important:** Positions are client-area pixels as written in the source (`GUICtrlCreate*(text, x, y, width, height)`). Every window uses **Verdana** with ClearType. Strings are from `Language/en.ini`.

## 1. Main Window

`_StartCoreGui` (`Firemin.au3:575`). Title `Firemin 11 : Build 8520 : 64-Bit`, 500×560.

### Header

| Control | Position | Content |
|---|---|---|
| Fox icon | 10,10 · 64×64 | icon `99`; on hover becomes `201` (`FireminH`). Click opens About. Tooltip shows version, AutoIt version and copyright |
| Animation | 10,10 · 64×64 | `Processing/64/Globe.ani`, only visible while checking for updates |
| Title | 86,15 | "Firemin 11", size 12 |
| Subtitle | 86,38 | "Start with loading the browser (select the filename)...", or "Checking for Updates" |

### "Load Browser" Group (10,95 · 480×210)

| Control | Position | Content / Action |
|---|---|---|
| Browser icon | 20,120 · 48×48 | extracted from the browser exe (`ShellExtractIcon`, 48 px) |
| Name and version | 78,125 | `ProductName` + `FileVersion` of the exe |
| Publisher | 78,145 | `CompanyName`, grey `#555555` |
| "Executable Path (librewolf.exe):" | 20,180 | grey |
| Exe path | 20,200 | blue `#086896`, hand cursor. **Click launches the browser** |
| "Usage \| Peak:" | 20,235 | right-aligned |
| Usage / peak | 150,235 | `X MB / Y MB`, green or red |
| "Process Count:" | 20,253 | |
| Count | 150,253 | number of browser processes |
| "Extended Usage:" | 20,283 | hard-coded, not translated |
| Extended usage | 150,283 | `X MB / Y MB` |
| **Browse** | 370,235 · 110×30 | default button; opens "Select Browser" (`*.exe`) |

### "Options" Group (10,315 · 480×160)

| Control | Position | Action |
|---|---|---|
| ☐ Reduce memory every : | 20,345 | `_SetBoost` |
| Interval combo | 210,343 · 110 | `_SetBoost`: restarts the timer immediately |
| "milliseconds" | 327,348 | |
| ☐ Only reduce memory if usage is over : | 20,368 | `_SetCleanLimit` |
| Limit combo | 290,369 · 55 | `_SetCleanLimit` |
| "MB" | 352,371 | |
| ☐ Start <browser> when Firemin starts | 20,391 | enables Save |
| ☐ Enable extended processes | 20,414 | `_SetExtendedProcsEnabled` |
| **Extended Processes** | 300,414 · 180×30 | opens **Preferences** |
| ☐ Start Firemin when Windows starts | 20,445 | ticked when `Firemin.lnk` exists in the Startup folder |

Unticking "Reduce memory every" disables the interval, limit and extended controls. Unticking the limit disables only the limit combo.

### Footer

| Control | Position | Content |
|---|---|---|
| "Settings updated successfully." | 10,485 | green, shown after Save |
| **Cancel** | 285,480 · 100×30 | closes the window (Firemin stays in the tray) |
| **Save** | 390,480 · 100×30 | disabled until something changes; `_SaveFireminConfig` |
| Separator | -10,516 · 500×1 | `#D6D6D6` |
| Status bar | 10,523 | "Reduce every 500 milliseconds if usage over 50 MB." |

The status bar picks the unit from the interval: milliseconds under 1 s, seconds under 1 min, minutes under 1 h, hours above.

> [!WARNING]
> **Save** writes the main ini section and creates or deletes `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Firemin.lnk`, pointing at the running exe. If an installed Firemin already has that shortcut, saving with the box ticked repoints it to this exe.

### Menus

Owner-drawn menus with icons (`GuiMenuEx.au3`): icon background `#F0F0F0`, menu background `#FFFFFF`.

| ID | Item | Icon | Action |
|---|---|---|---|
| `3` | **File** | | |
| `5` | Preferences | `265` (gear) | `_ShowPreferencesDlg` |
| `6` | ─ | | |
| `7` | Close `Shift+Alt+F4` | `267` | `_ShutdownProgram` |
| `4` | **Help** | | |
| `8` | Check for updates | `268` | `_CheckForUpdates` |
| `9` | ─ | | |
| `10` | Rizonesoft Home | `269` | rizonesoft.com |
| `11` | More Downloads | | rizonesoft.com/downloads/ |
| `12` | Get Support | `270` | rizonesoft.com/contact-us/ |
| `13` | ─ | | |
| `14` | Create an issue | `271` (GitHub) | github.com/rizonesoft/Firemin/issues (deleted repository) |
| `15` | Donate to our Cause | | PayPal |
| `16` | ─ | | |
| `17` | About Firemin | `272` | `_About_ShowDialog` |

IDs are the control IDs AutoIt assigns in creation order. A `WM_COMMAND` with the ID triggers the item.

## 2. Tray Menu

See [architecture.md](architecture.md#3-tray-and-main-loop). The tray tooltip is the window title.

## 3. Preferences

`_ShowPreferencesDlg` (`Firemin.au3:1402`). 450×500, topmost, owned by the main window, which turns semi-transparent and disabled while it is open. Opened from File > Preferences, the **Extended Processes** button and the tray **Extended Processes** item. Tabs at 10,10 · 430×430.

### General

| Control | Position |
|---|---|
| "Notifications" group | 25,50 · 400×85 |
| ☐ Show tray notifications | 45,80 |
| "Extended Processes" group | 25,150 · 400×270 |
| Help text ("...The list must be comma separated...") | 45,180 |
| List edit box | 45,250 · 365×150, vertical scroll |

### Performance

| Control | Position |
|---|---|
| "Priority" group | 25,50 · 400×130 |
| "Set process priority:" | 35,80 |
| Low / Below Normal / Normal / Above Normal / High / Realtime combo | 35,105 · 200 |
| Battery icon | 350,80 · 48×48, icons `259`–`264` for the **current** process priority |
| ☐ Save priority above high (not recommended). | 35,145 |
| "Memory" group | 25,200 · 400×70 |
| ☐ Reduce memory on low memory systems. | 35,235 (no effect in this build) |

Changing the priority applies it to Firemin immediately.

### Language

| Control | Position |
|---|---|
| "Language" group | 25,50 · 400×350 |
| Current flag and name | 40,90 and 80,98 |
| List (Language and Code columns, with flags) | 40,135 · 365×200 |
| "Select the language you prefer and press the Save button..." | 40,350 |

The list starts with English and adds every `.ini` in the `Language` folder.

### Buttons

| Control | Position | Action |
|---|---|---|
| "Preferences Updated" | 25,455 | green, after Save |
| **Save** | 210,450 · 100×30 | `__SavePreferences` |
| **Cancel** | 320,450 · 100×30 | closes without saving |

## 4. About

`_About_ShowDialog` (`Includes/About.au3`). 420×500. Opened from Help, the tray, and a click on the fox.

- Icon, name, "Version 11.8.3.8520", "Build with AutoIt version 3.3.16.1", "Copyright © <current year> Rizonesoft".
- PayPal button (`216`/`217`) and South Africa flag (`218`/`219`, links to Wikipedia).
- Homepage, License (GNU General Public License 3) and Get Support links.
- "Contributors" group with the credits.
- Disk bar `(C:) X GB FREE OF Y GB (Z%)`, refreshed every 3 s.
- RAM bar, refreshed every 5 s.
- Facebook (`220`/`221`) and GitHub (`222`/`223`) at the bottom, **Ok** button.

## 5. Donate

`_Donate_ShowDialog`. 400×320. Shown on exit, once per build per computer. Heart icon (`215`), the donation text, and a 64 px PayPal button (`216`).

## 6. Update

300×250, topmost. Title is **Update available**, **Congratulations!** or **Something went wrong!**. Shows the current build (red) and the server build (blue), the "Do not check for updates at startup" checkbox, and **Read more** / **Close** buttons.

## 7. Embedded Icons

| ID | File | Used for |
|---|---|---|
| `99` | `Firemin.ico` | program and window icon |
| `201` | `FireminH.ico` | fox on hover |
| `202`–`208` | `logging/*.ico` | Information, Complete, Cross, Exclamation, Smiley-Glass, Skull, Snowman |
| `209` | `Update.ico` | Update window |
| `210` | `Error.ico` | |
| `211`–`215` | `Dialogs/*.ico` | Check, Error, Gear (Preferences), Information, Love (Donate) |
| `216`–`223` | `About/*.ico` | PayPal, South Africa, Facebook, GitHub, each with its hover (`H`) variant |
| `224`–`258` | `Flags/*.ico` | 35 flags, `en` to `zh-TW` |
| `259`–`264` | `Power/Power-0..5.ico` | priority Low to Realtime |
| `265`–`272` | `Menus/*.ico` | Gear, Logbook, Close, Update, Home, Support, GitHub, About |

The list comes from the `#AutoIt3Wrapper_Res_Icon_Add` directives, in order. `tools/embed-icons.ps1` reads the same list.
