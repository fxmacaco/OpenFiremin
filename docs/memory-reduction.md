# Memory Reduction Guide

> **Important:** This guide explains exactly what Firemin does to the browser's memory, from the code in `src/Firemin.au3`.

| Function | Line | Role |
|---|---|---|
| `_ClearProcessesWorkingSet` | 1282 | main timer: measures and reduces the browser |
| `_ClearExtendedProcs` | 1350 | walks the extended process list |
| `_ClearProcessWorkingSet` | 1308 | measures and reduces one extended process |
| `_UpdateStatLabels` | 1367 | writes the numbers to the window and resets the counters |

## 1. What "Reduce" Means

A reduction is one call to **`EmptyWorkingSet`** (`_WinAPI_EmptyWorkingSet(PID)`) per process. The Windows API removes **every** page from the process working set:

- modified private pages go to the modified page list and then to the page file;
- clean and shared pages (DLLs, mapped files) go to the standby list.

Physical RAM becomes available to other programs. **The memory the browser committed does not shrink.** When the browser touches a page again, Windows brings it back: a soft fault if it is still on the standby list, a hard fault if it went to disk.

Measured on LibreWolf, 25 processes, right after a reduction:

| Measure | Value |
|---|---|
| Working set, sum (what Firemin shows) | 177.51 MB |
| Private working set (what Task Manager shows) | 190.85 MB |
| Peak working set, sum | 9,293.88 MB |
| Private committed memory | **5,793.05 MB** |

The browser still has almost 6 GB committed. It is just not in active RAM.

## 2. The Main Timer

```autoit
Func _ClearProcessesWorkingSet()
    If Not $g_iLimitEnabled Then
        $g_iCleanLimit = 0
    EndIf
    $aProcessList = ProcessList($g_sCoreProcess)          ; every process with the browser exe name
    $g_iProcessesCount = $aProcessList[0][0]
    If Not @error Then
        For $x = 1 To $g_iProcessesCount
            $g_iCoreProcessUsage += _GetProcessUsage(PID, 2)   ; WorkingSetSize
            $g_iCoreProcessPeak  += _GetProcessUsage(PID, 1)   ; PeakWorkingSetSize
            If $g_iCoreProcessUsage > $g_iCleanLimit * 1024 * 1024 Then
                _WinAPI_EmptyWorkingSet(PID)
            EndIf
        Next
    EndIf
    _ClearExtendedProcs()
EndFunc
```

Every `Boost` milliseconds:

### Step 1 — Limit

With the limit checkbox off, the limit becomes `0`: everything is reduced.

### Step 2 — Process list

Lists **all** processes with the browser's exe name (`librewolf.exe`, `firefox.exe`, ...). Modern browsers run dozens.

### Step 3 — Accumulate and reduce

For each process, adds its current and peak working set to running totals. **If the running total so far** is over the limit, empties **this** process.

### Step 4 — Extended processes and labels

Handles the extended processes, then updates the window.

## 3. The Limit Is Cumulative

The comparison uses the **running total**, not each process's own usage. With a 100 MB limit and four 40 MB processes:

| Process | Running total | Over 100 MB? | Reduced? |
|---|---|---|---|
| 1 | 40 | no | no |
| 2 | 80 | no | no |
| 3 | 120 | yes | **yes** |
| 4 | 160 | yes | **yes** |

The first processes in the list are skipped until the total passes the limit.

## 4. "Reduce memory every" Does Not Stop Reduction

The timer is registered in `_StartCore` **unconditionally**, and `_ClearProcessesWorkingSet` **never reads** `$g_iBoostEnabled`. Unticking the checkbox only:

- disables the other option controls;
- paints the usage label black instead of red or green;
- **stops reduction of the extended processes**, because `_ClearProcessWorkingSet` does read `$g_iBoostEnabled`.

> [!NOTE]
> Verified by test: with the checkbox unticked, a 300 MB test process was still reduced to 0 MB.

## 5. Extended Processes

```autoit
Func _ClearExtendedProcs()
    If $g_iExtProcsEnabled Then
        $aProcs = StringSplit($g_sExtendedProcs, ",")
        For $x = 1 To $aProcs[0]
            _ClearProcessWorkingSet(StringStripCR(StringStripWS($aProcs[$x], 3)))
        Next
    EndIf
    _UpdateStatLabels()
EndFunc
```

- The list comes from `ExtendedProcs` (default `plugin-container.exe`), **comma** separated. Leading and trailing spaces are trimmed.
- Each name goes through the same math as the browser: running total, limit check, `EmptyWorkingSet`.
- Requires **both** "Enable extended processes" **and** "Reduce memory every" ticked.
- One running total is shared by every name in the list.

## 6. The Window Labels

`_UpdateStatLabels` runs at the end of each cycle:

| Label | Content |
|---|---|
| **Usage \| Peak** | working set sum / peak sum, MB with 2 decimals |
| **Process Count** | number of browser processes |
| **Extended Usage** | the same pair for extended processes |

| Colour | When |
|---|---|
| green | default |
| red | Boost and limit on, and usage over the limit |
| black | "Reduce memory every" unticked |

The usage shown is measured **before** that cycle's reduction, so with an active browser it keeps moving: it shows how much the browser pulled back since the previous cycle. Peak is the sum of each process's `PeakWorkingSetSize`, the largest working set it ever had, and does not drop after a reduction. All four counters reset to `0` after the labels are written.

## 7. Why Firemin and Task Manager Disagree

1. **They measure different things.** Firemin sums the full working set, including pages shared between processes (DLLs, shared memory). Task Manager shows the **private** working set only.
2. **The value oscillates.** Each cycle Firemin empties the browser and the browser pulls pages back. Each program samples at a different moment.
3. **Firemin shows the pre-reduction value** (section 6).

## 8. Priority

Preferences applies `ProcessSetPriority(@ScriptName, ...)`. `@ScriptName` is **`Firemin.exe` itself**, not the browser.

> [!NOTE]
> Verified by test: with Above Normal, Firemin ran at AboveNormal and the test browser process stayed at Normal.

Realtime is only saved to the ini with "Save priority above high" ticked; otherwise High is saved.

## 9. Low-Memory Reduction (Disabled)

```autoit
Func _ReduceMemory()
    If MemGetStats()[0] > $g_iMaxSysMemoryPerc And $g_iReduceMemory = 1 Then
        _WinAPI_EmptyWorkingSet()     ; no PID: Firemin itself
    EndIf
EndFunc
```

It would trim **Firemin itself** when system RAM load passes 80%. Both lines that registered its timer are **commented out** (lines 547 and 562). "Reduce memory on low memory systems" is saved to the ini and has no effect in this build.
