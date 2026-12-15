<h1 align="center">Open Firemin</h1>

<p align="center">
  <img src="https://img.shields.io/badge/AutoIt-3.3.16.1_x64-3f3f46?style=for-the-badge&logo=windows&logoColor=ffffff&labelColor=09090b" alt="AutoIt 3.3.16.1 x64" />
  <img src="https://img.shields.io/badge/PowerShell-5.1-52525b?style=for-the-badge&logo=powershell&logoColor=ffffff&labelColor=09090b" alt="PowerShell 5.1" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-GPLv3-18181b?style=for-the-badge&labelColor=09090b" alt="GPLv3 License" />
  </a>
</p>

<p align="center">
  <img src="assets/fx.webp" alt="fx" height="150" />
</p>

## Structure

```text
OpenFiremin/
├── src/
│   ├── Includes/
│   ├── Resources/
│   ├── data/
│   └── Firemin.au3
├── tools/
├── docs/
├── build.ps1
└── LICENSE
```

## Build

Requires AutoIt 3.3.16.1 and PowerShell 5.1.

```powershell
.\build.ps1
.\build.ps1 -AutoIt "D:\AutoIt3"   # if AutoIt is not in Program Files (x86)
```

Output is placed in `build/`:
- `Firemin.exe`
- `Language/`
- `Processing/`
- `Docs/`

## Run

```powershell
.\build\Firemin.exe
```

## Documentation

| Guide | What It Covers |
|---|---|
| **[Source Provenance](docs/source-provenance.md)** | Deleted repository, Software Heritage IDs, byte-for-byte proof against the signed binary |
| **[Build & Verification](docs/build.md)** | What `build.ps1` does and how to verify a build against the official `Firemin.exe` |
| **[Architecture](docs/architecture.md)** | Startup order, single instance, tray, timers, windows, shutdown, localization, updates |
| **[Memory Reduction](docs/memory-reduction.md)** | What Firemin actually does to the browser's memory |
| **[Interface Reference](docs/interface.md)** | Every window, control, menu ID and embedded icon |
| **[Configuration](docs/configuration.md)** | Every `Firemin.ini` key and default |
| **[Source Findings](docs/source-findings.md)** | Bugs and surprises in the original source |
| **[AU3!EA06 Format](docs/au3-ea06-format.md)** | Compiled AutoIt script format and `tools/au3extract.py` |

## License & Legal

Licensed under the [GNU General Public License v3](LICENSE).

Firemin is free software by Derick Payne (Rizonesoft), released under the GPLv3. The original repository was removed from GitHub; this copy of the 11.8.3.8520 source was recovered from the Software Heritage archive and verified against the official signed binary. Not affiliated with or endorsed by Rizonesoft.
