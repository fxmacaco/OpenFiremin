# Source Provenance Guide

> **Important:** This guide covers where the code in `src/` came from and how it was proven to be the source of the official Firemin 11.8.3.8520 binary.

## 1. The Missing Repository

The Firemin binary links to `https://github.com/rizonesoft/Firemin` (Help > Create an issue, and the GitHub icon in About). That repository no longer exists: `git clone` returns `Repository not found`. On 2026-12-13 the `rizonesoft` account had 26 public repositories, none of them Firemin or any other AutoIt project.

Third-party repositories named Firemin on GitHub are not usable:

| Repository | Content |
|---|---|
| `Sylfaen2/Firemin` | Copy from 2017–2018 of a much older version |
| `orientacaoemtecnologia/Firemin` | A single `Firemin.zip`, no history |
| Others | Unrelated projects (Firemind, fireminder, ...) |

## 2. The Software Heritage Snapshot

[Software Heritage](https://www.softwareheritage.org/) visited the official repository five times:

| Visit date | Snapshot |
|---|---|
| 2019-06-07 | `aa3ee829956adf097bc9a9254c8a2fb94465ceab` |
| 2019-08-05 | `aa3ee829956adf097bc9a9254c8a2fb94465ceab` |
| 2020-01-27 | `247815359396616d7d9dc099b724fb5a4d14cff4` |
| 2020-12-24 | `6f55e2a60447733228cbecadb9510c8a241b3dda` |
| **2024-12-15** | **`08c1782c867a020d0db07a16ba5e6d33481fea76`** |

The 2024-12-15 visit is ten days after build 8520 (December 5, 2024).

| Item | Value |
|---|---|
| Origin | `https://github.com/rizonesoft/Firemin` |
| Branch | `refs/heads/main` |
| Revision | `eadd9645a8f9c7430d10cbcd1b0ba79f765f2809` |
| Commit date | 2024-12-08 10:51:04 +02:00 |
| Commit message | `Released Watermin, Chromin, and Edgemin` |
| Root directory | `swh:1:dir:1e27de12e858a8277d7b79a09c4c7978002981a0` |
| `Firemin/` directory | `swh:1:dir:4d58828e13a2536bc69fe1a886105e6c3aa86952` |

Branch history at that revision:

```text
eadd9645a8 2024-12-08 Released Watermin, Chromin, and Edgemin
00e7dc91c9 2024-12-06 Added Watermin, Chromin, and Edgemin
70217dfc7b 2024-12-02 Small code changes
c38de4003d 2024-11-30 Updated language files.
27c21a5026 2024-11-30 Update .gitignore to exclude executables and ISS files
714361b5f4 2024-11-30 Updated .gitignore
b00dd14897 2024-11-30 Initial Release
8603362468 2024-11-30 Initial commit
```

The 2024 repository held four sibling programs: Firemin, Chromin, Edgemin and Watermin. Only the `Firemin/` directory was taken.

## 3. The Downloaded Package

Fetched through the Software Heritage vault API (`/api/1/vault/flat/swh:1:dir:4d58828e.../raw/`):

| Item | Value |
|---|---|
| File | `swh-dir-4d58828e13a2536bc69fe1a886105e6c3aa86952.tar.gz` |
| Size | 344,508 bytes |
| SHA-256 | `C84ED2DF3F69566A0EFA4E8C300761B023AE0EF8BB819BEEF4AEF55BEBAE76D7` |
| Files | 152 |

Mapping into this repository, with no file changed:

| Package path | Repository path |
|---|---|
| `source/Firemin.au3`, `source/Firemin.ini` | `src/` |
| `source/Includes/` | `src/Includes/` |
| `source/Resources/` | `src/Resources/` |
| `Language/`, `Processing/`, `Docs/` | `src/data/` |

## 4. The Proof

### Step 1 — Declared version

```autoit
#AutoIt3Wrapper_Res_Fileversion=11.8.3.8520
#AutoIt3Wrapper_Res_ProductVersion=11
```

`Docs/Changes.txt` ends with:

```text
Version 11.8.3.8520 (DECEMBER 5, 2024)
Version 11.8.3.8516 (NOVEMBER 30, 2024)
Version 11.8.3.8509 (NOVEMBER 20, 2024)
```

### Step 2 — Companion files

| Files | Compared with the installed copy |
|---|---|
| 19 language files (`Language/*.ini`) | Byte-identical |
| 3 documents (`Docs/*.txt`) | Identical except line endings (LF in git, CRLF in the installer) |

### Step 3 — Compiled script

The deciding check. `src/Firemin.au3` was compiled with Aut2Exe 3.3.16.1 x64, the same version that built the original. The `RCDATA\SCRIPT` resource of both executables was then decrypted and decompressed with `tools/au3extract.py`:

| Script | Size | SHA-256 |
|---|---|---|
| Official signed `Firemin.exe` | 2,819,145 | `73F974F72C236FDD4C1392ED4AA67479F744A78C68FB0CA43884A0133052A432` |
| Built from `src/` | 2,819,145 | `73F974F72C236FDD4C1392ED4AA67479F744A78C68FB0CA43884A0133052A432` |

**0 differing bytes out of 2,819,145.** The token stream holds every variable name, string, number and line of the program, including the AutoIt UDF libraries. Different source would produce a different script.

> [!NOTE]
> The compressed size inside the exe differs between builds (510,656 bytes in the original), and so does the entry header, which stores the temporary build path and timestamps. Only the decompressed content is compared.

Steps to reproduce are in [build.md](build.md#3-verifying-against-the-official-binary).

## 5. What the Source Does Not Include

- **Authenticode signature.** The official exe is signed by "Open Source Developer, Derick Payne" (Certum). Builds from this repository are unsigned.
- **Installer script.** The author's `.gitignore` excludes the Inno Setup `.iss` files.
- **16 px animation.** `Processing\16\Process.ani` is referenced in the code but absent from both the installer and the repository. The code checks that the file exists before using it.
