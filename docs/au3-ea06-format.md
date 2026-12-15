# AU3!EA06 Format Guide

> **Important:** This guide documents the compiled AutoIt script format used by Firemin and the extractor in `tools/au3extract.py`. It is only needed to verify the source against a binary.

A compiled AutoIt executable is the AutoIt interpreter plus the script, stored as an `RCDATA` resource named `SCRIPT`. Since AutoIt 3.2.6 that resource uses the **EA06** format:

- a header with a signature;
- one or more file **entries**;
- entry name, path and sizes **encrypted**;
- content **compressed** with a custom LZSS;
- the script inside it **tokenized**, not plain text.

`tools/au3extract.py` is about 200 lines of plain Python with no dependencies. Extracting the `SCRIPT` resource from an exe is covered in [build.md](build.md#3-verifying-against-the-official-binary).

```powershell
python -I tools\au3extract.py <SCRIPT resource> <output folder>
```

Output on the official Firemin 8520:

```text
entry 1: >>>AUTOIT NO CMDEXECUTE<<< | ... | comp=0 0->0
entry 2: >>>AUTOIT SCRIPT<<< | C:\Users\DerickPayne\AppData\Local\AutoIt v3\Aut2Exe\autC4EE.tmp.tok | comp=1 510656->2819145
  lines: 30877
```

Files written: `script.bin` (decompressed tokens) and `script-tokens.au3` (readable code).

## 1. Header

| Offset | Size | Content |
|---|---|---|
| `0` | 16 | binary signature |
| `16` | 8 | `AU3!EA06` (ASCII) |
| `24` | 16 | control bytes |
| `40` | ... | first entry |

Entries start at offset `40`. The extractor reads entries until the `FILE` marker no longer decrypts.

## 2. Cipher: the LAME Generator

Every encrypted field is XORed with a pseudo-random byte stream. The generator is **LAME** (the one from the MP3 encoder), not the Mersenne Twister used by older AutoIt versions. With MT the `FILE` marker never appears; with LAME it appears at offset `40`.

### Seeding

```python
g = [0] * 17
for i in range(17):
    seed = (1 - seed * 0x53A9B4FB) & 0xFFFFFFFF
    g[i] = seed
c0, c1 = 0, 10
for _ in range(9):   # warm-up: 9 calls discarded
    f()
```

### Each step

```python
r = (rol(g[c0], 9) + rol(g[c1], 13)) & 0xFFFFFFFF
g[c0] = r
c0 = 16 if c0 == 0 else c0 - 1
c1 = 16 if c1 == 0 else c1 - 1
# r becomes a double in [0, 1): 20 low bits into the mantissa, fixed exponent
lo = (r << 20) & 0xFFFFFFFF
hi = ((r >> 12) | 0x3FF00000) & 0xFFFFFFFF
return double(hi:lo) - 1.0
```

### Key byte

The generator advances **twice** per encrypted byte. Only the second result is used: `byte = int(f() * 256)`.

## 3. Entry Layout

| Field | Size | Decryption |
|---|---|---|
| Marker | 4 | LAME seed `0x18EE` → `FILE` |
| Name length | 4 | `value ^ 0xADBC` = UTF-16 chars (`n`) |
| Name | 2·n | LAME seed `0xB33F + n`, UTF-16LE |
| Path length | 4 | `value ^ 0xF820` = chars (`m`) |
| Path | 2·m | LAME seed `0xF479 + m`, UTF-16LE |
| Compressed flag | 1 | `1` = compressed |
| Compressed size | 4 | `value ^ 0x87BC` |
| Decompressed size | 4 | `value ^ 0x87BC` |
| CRC | 4 | `value ^ 0xA685` |
| Timestamps | 16 | creation and modification (FILETIME) |
| Data | compressed size | LAME seed `0x2477` |

Special names: `>>>AUTOIT SCRIPT<<<` is the script; `>>>AUTOIT NO CMDEXECUTE<<<` is an empty entry that disables `/AutoIt3ExecuteScript`. Files added with `FileInstall` would appear as normal entries with their source path. Firemin has none.

## 4. EA06 Compression (LZSS)

Decrypted data starts with `EA06` and the decompressed size as a 4-byte **big-endian** integer. Then a **bit** stream, most significant bit first:

```text
bit 1   -> literal: next 8 bits are one byte
bit 0   -> copy: 15 bits of distance, then the length
```

| Bits read | Value | Length |
|---|---|---|
| 2 | 0–2 | value + 3 |
| 2 = `11`, then 3 | 0–6 | value + 3 + 3 |
| 3 = `111`, then 5 | 0–30 | value + 3 + 10 |
| 5 = `11111`, then 8 | 0–254 | value + 3 + 41 |
| 8 = `0xFF`, then 8, repeated while `0xFF` | | value + 3 + 296 + 255·k |

Copies read `output[-distance]` byte by byte, so overlapping runs work as in any LZ77.

## 5. Token Stream

The decompressed script is not text. It starts with a `uint32` **line count**, and each line is a token sequence ending in `0x7F`.

| Byte | Meaning | Payload |
|---|---|---|
| `0x00` | keyword | `uint32` index into the interpreter table |
| `0x01` | built-in function | `uint32` index |
| `0x05` | 32-bit integer | `int32` |
| `0x10` | 64-bit integer | `int64` |
| `0x20` | float | `double` |
| `0x30` | keyword as text ¹ | string |
| `0x31` | built-in function name ¹ | string |
| `0x32` | macro (`@ScriptDir`) | string |
| `0x33` | variable (`$x`) | string |
| `0x34` | user function ¹ | string |
| `0x35` | object property (`.x`) | string |
| `0x36` | string literal | string |
| `0x37` | directive / preprocessor ¹ | string |
| `0x40`–`0x58` | operators | none |
| `0x7F` | end of line | none |

¹ The extractor writes `0x30`, `0x31`, `0x34` and `0x37` the same way: the bare string. Their names follow the known format description and were not checked one by one.

Operators from `0x40`, in order: `, = > < <> >= <= ( ) + - / * & [ ] == ^ += -= /= *= &= ? :`.

### Strings

A string is `uint32 n` (characters) followed by `2·n` UTF-16LE bytes XORed with the **length itself**:

```python
raw[i]   ^= n & 0xFF          # low byte of each character
raw[i+1] ^= (n >> 8) & 0xFF   # high byte
```

Applying the key only to the low byte decodes strings up to 255 characters and corrupts longer ones. The high byte of the length is part of the key.

Names (variables, functions, keywords) are stored **upper-case**, so extracted code reads like `GLOBAL CONST $CNT_MENUICONS = 8`.

## 6. From Tokens Back to Compilable Code

Lost at compile time and not recoverable:

- comments;
- indentation and blank lines;
- name casing;
- `#include` structure (every UDF and the 12 Firemin includes are inlined into one file);
- `#AutoIt3Wrapper_*`, `#Region` and other directives.

Two fixes make the output compile:

- **Long lines.** AutoIt rejects lines over 4,095 characters. `_join` breaks lines with ` _` (continuation) before 3,500 characters. The longest line in Firemin 8520 is 1,598 characters.
- **Long strings.** Strings over 800 characters are split into pieces joined with `" & _`. Each piece is escaped on its own so a `""` is never cut in half. Without this, Aut2Exe stops with "Unterminated string".

## 7. Why the Extracted Code Is Not the Source

The extracted code compiles and behaves like the original, but recompiling it does **not** produce the same script: a text diff against the original's extraction shows 2,785 differing lines. Almost all are negative numbers (`$OBJID_TITLEBAR = -2` comes back as `= + -2`); the rest are the split long strings. It also has no comments, casing, separate includes or directives.

That is why `src/` holds the **official source** ([source-provenance.md](source-provenance.md)), and the extractor is used for one thing: proving the official source matches the binary by comparing the script of each exe.

> [!NOTE]
> The extractor only reads bytes and writes files. It never runs anything from the analysed binary. Run it with `python -I`.
