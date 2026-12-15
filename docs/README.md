# Documentation

Technical notes on the Firemin 11.8.3.8520 source: where it came from, how it builds, and what the code actually does. None of it is needed to compile.

| Guide | What It Covers |
|---|---|
| **[Source Provenance](source-provenance.md)** | Deleted GitHub repository, Software Heritage snapshot IDs, package hash, byte-for-byte proof against the signed binary |
| **[Build & Verification](build.md)** | What `build.ps1` does, why the version resource and icons matter, verifying the script against the official `Firemin.exe` |
| **[Architecture](architecture.md)** | Source files, startup order, single instance, tray menu, timers, windows, shutdown, localization, update check |
| **[Memory Reduction](memory-reduction.md)** | `EmptyWorkingSet`, usage and peak math, the cumulative limit, extended processes, label colours |
| **[Interface Reference](interface.md)** | Every window, control, position, menu ID, and the embedded icons `99` and `201`–`272` |
| **[Configuration (`Firemin.ini`)](configuration.md)** | Every key, defaults, portable vs AppData mode, `[Safemode]` and `[Donate]` |
| **[Source Findings](source-findings.md)** | Bugs and behaviour in the original source that the UI does not suggest |
| **[AU3!EA06 Format](au3-ea06-format.md)** | Compiled AutoIt script format: LAME cipher, EA06 LZSS, token stream, and `tools/au3extract.py` |

Source locations are cited as `Firemin.au3:1282`, meaning `src/Firemin.au3`, line 1282.
