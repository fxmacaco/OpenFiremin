# Source Findings

Behaviour in build 8520 that the interface does not suggest. The source was **not changed**: everything below is still in `src/`, so the build stays byte-identical to the original.

**Verified by test** means it was measured with test processes during the reverse engineering. **From the source** means it comes from reading the code only.

| # | Finding | Basis |
|---|---|---|
| 1 | "Reduce memory every" does not stop browser reduction | Verified by test |
| 2 | "Reduce memory on low memory systems" does nothing | From the source |
| 3 | Priority applies to Firemin, not the browser | Verified by test |
| 4 | The limit is compared against a running total | From the source |
| 5 | Turning the limit off wipes the limit value | From the source |
| 6 | Exiting can close another Firemin | From the source |
| 7 | Single-instance lock depends on elevation | From the source |
| 8 | The extended list only accepts commas | From the source |
| 9 | `[Incognito]` is never read | From the source |
| 10 | The displayed usage is the pre-reduction value | From the source |

### 1. "Reduce memory every" does not stop browser reduction
* **Behaviour:** the `_ClearProcessesWorkingSet` timer is always registered (`Firemin.au3:548`) and never reads `BoostEnabled`. With the checkbox unticked, a 300 MB test process was still reduced to 0 MB.
* **Effect:** the checkbox only stops reduction of the extended processes and changes the label colour. Closing Firemin is the only way to stop it.

### 2. "Reduce memory on low memory systems" does nothing
* **Behaviour:** both `AdlibRegister("_ReduceMemory", ...)` lines are commented out (`Firemin.au3:547`, `:562`). The option is saved to the ini and never read by live code.
* **Effect:** even if enabled, `_ReduceMemory` would trim **Firemin itself** (`_WinAPI_EmptyWorkingSet()` with no PID), not the browser.

### 3. Priority applies to Firemin, not the browser
* **Behaviour:** "Set process priority" calls `ProcessSetPriority(@ScriptName)`, and `@ScriptName` is `Firemin.exe`.
* **Effect:** with Above Normal, Firemin ran at AboveNormal and the test browser process stayed at Normal.

### 4. The limit is compared against a running total
* **Behaviour:** each process's usage is added to an accumulator, and the limit is checked against the accumulator up to that process.
* **Effect:** the first processes in the list are not reduced until the total passes the limit. Example in [memory-reduction.md](memory-reduction.md#3-the-limit-is-cumulative).

### 5. Turning the limit off wipes the limit value
* **Behaviour:** with "Only reduce memory if usage is over" unticked, every timer cycle runs `$g_iCleanLimit = 0`.
* **Effect:** clicking Save afterwards writes `ReduceLimit=0`, not the number shown in the combo.

### 6. Exiting can close another Firemin
* **Behaviour:** `_TerminateProgram`, registered to run on exit, calls `ProcessClose(ProcessExists(@ScriptName))`. `ProcessExists` returns the **first** process with that name.
* **Effect:** with two copies running (one installed, one portable), closing one can kill the other.

### 7. Single-instance lock depends on elevation
* **Behaviour:** the lock is `_Singleton(<window title>)`. When elevated, the title gains the `Administrator ~ ` prefix.
* **Effect:** a normal copy and an elevated copy do not see each other and both run.

### 8. The extended list only accepts commas
* **Behaviour:** the list is split on `,`. The edit box accepts several lines.
* **Effect:** names written one per line **without** commas become one invalid name.

### 9. `[Incognito]` is never read
* **Behaviour:** the example ini has an `[Incognito]` section with private-window arguments.
* **Effect:** no code in this build reads it.

### 10. The displayed usage is the pre-reduction value
* **Behaviour:** each cycle measures and reduces in the same loop.
* **Effect:** the number shown is what the browser had right before it was emptied, so it oscillates and never shows the low value right after a reduction.

## Minor

- Preferences calls `GUISetIcon(..., $g_hAboutGui)`: the icon goes to the About window handle, not Preferences.
- `_ClearProcessesWorkingSet` reads `$aProcessList[0][0]` before checking `@error`.
- The main window Save button event is registered twice (lines 695 and 719). No visible effect.
- Help > Create an issue and the About GitHub icon point to `github.com/rizonesoft/Firemin`, which no longer exists.
- The uncompiled code path uses `$g_sThemesDir` (75 references in `_SetResources` and Preferences), which is never declared. Only the compiled exe works.
- The "Extended Usage:" label is hard-coded English, outside the language files.
