"""Extracts and disassembles a compiled AutoIt script (AU3!EA06 format) from a SCRIPT resource.
Usage: python -I au3extract.py <SCRIPT> <output_dir>
Only reads bytes; never runs anything from the analysed file.
"""
import os
import struct
import sys


def _rol(x, n):
    return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF


class LAME:
    """Generator used by the EA06 format (AutoIt 3.2.6+)."""

    def srand(self, seed):
        self.g = [0] * 17
        for i in range(17):
            seed = (1 - seed * 0x53A9B4FB) & 0xFFFFFFFF
            self.g[i] = seed
        self.c0, self.c1 = 0, 10
        for _ in range(9):
            self.f()

    def f(self):
        r = (_rol(self.g[self.c0], 9) + _rol(self.g[self.c1], 13)) & 0xFFFFFFFF
        self.g[self.c0] = r
        self.c0 = 16 if self.c0 == 0 else self.c0 - 1
        self.c1 = 16 if self.c1 == 0 else self.c1 - 1
        lo, hi = (r << 20) & 0xFFFFFFFF, ((r >> 12) | 0x3FF00000) & 0xFFFFFFFF
        return struct.unpack("<d", struct.pack("<II", lo, hi))[0] - 1.0

    def nxt(self):
        self.f()
        return int(self.f() * 256.0) & 0xFF


def dec(data, key):
    g = LAME()
    g.srand(key)
    return bytes(b ^ g.nxt() for b in data)

class Bits:
    def __init__(self, d):
        self.d, self.pos, self.bit = d, 0, 0

    def get(self, n):
        v = 0
        for _ in range(n):
            byte = self.d[self.pos] if self.pos < len(self.d) else 0
            v = (v << 1) | ((byte >> (7 - self.bit)) & 1)
            self.bit += 1
            if self.bit == 8:
                self.bit, self.pos = 0, self.pos + 1
        return v


def decompress(d):
    assert d[:4] == b"EA06", d[:4]
    size = struct.unpack(">I", d[4:8])[0]
    bs = Bits(d[8:])
    out = bytearray()
    while len(out) < size:
        if bs.get(1):
            out.append(bs.get(8))
            continue
        off = bs.get(15)
        add, b = 0, bs.get(2)
        if b == 3:
            add, b = 3, bs.get(3)
            if b == 7:
                add, b = 10, bs.get(5)
                if b == 31:
                    add, b = 41, bs.get(8)
                    if b == 0xFF:
                        add, b = 296, bs.get(8)
                        while b == 0xFF:
                            add += 0xFF
                            b = bs.get(8)
        ln = b + 3 + add
        for _ in range(ln):
            out.append(out[-off])
    return bytes(out)


OPS = {0x40: ",", 0x41: "=", 0x42: ">", 0x43: "<", 0x44: "<>", 0x45: ">=", 0x46: "<=", 0x47: "(", 0x48: ")",
       0x49: "+", 0x4A: "-", 0x4B: "/", 0x4C: "*", 0x4D: "&", 0x4E: "[", 0x4F: "]", 0x50: "==", 0x51: "^",
       0x52: "+=", 0x53: "-=", 0x54: "/=", 0x55: "*=", 0x56: "&=", 0x57: "?", 0x58: ":"}


def _join(tokens):
    """Joins a line's tokens, breaking with ' _' before AutoIt's 4095-character line limit."""
    lines, cur = [], ""
    for tk in tokens:
        first = tk.split("\n", 1)[0]
        if cur and len(cur) + 1 + len(first) > 3500:
            lines.append(cur + " _")
            cur = ""
        cur = (cur + " " + tk) if cur else tk
        if "\n" in cur:
            head, cur = cur.rsplit("\n", 1)
            lines.append(head)
    lines.append(cur)
    return "\n".join(lines)


def deassemble(b):
    p = 0
    lines = struct.unpack_from("<I", b, p)[0]
    p += 4
    out, cur = [], []
    while p < len(b) and len(out) < lines:
        t = b[p]
        p += 1
        if t == 0x7F:
            out.append(_join(cur))
            cur = []
        elif t in (0x00, 0x01):  # keyword / built-in function by index
            cur.append("<%s%d>" % ("kw" if t == 0 else "fn", struct.unpack_from("<I", b, p)[0]))
            p += 4
        elif t == 0x05:
            cur.append(str(struct.unpack_from("<i", b, p)[0]))
            p += 4
        elif t == 0x10:
            cur.append(str(struct.unpack_from("<q", b, p)[0]))
            p += 8
        elif t == 0x20:
            cur.append(repr(struct.unpack_from("<d", b, p)[0]))
            p += 8
        elif 0x30 <= t <= 0x3F:
            n = struct.unpack_from("<I", b, p)[0]
            p += 4
            raw = bytearray(b[p:p + n * 2])
            p += n * 2
            k = n & 0xFF
            for i in range(0, len(raw), 2):
                raw[i] ^= k
                raw[i + 1] ^= (n >> 8) & 0xFF
            s = raw.decode("utf-16-le", "replace")
            if t == 0x33:
                cur.append("$" + s)
            elif t == 0x32:
                cur.append("@" + s)
            elif t == 0x36:
                parts = [s[i:i + 800] for i in range(0, len(s), 800)] or [""]
                cur.append(" & _\n".join('"' + x.replace('"', '""') + '"' for x in parts))
            elif t == 0x35:
                cur.append("." + s)
            else:
                cur.append(s)
        elif t in OPS:
            cur.append(OPS[t])
        else:
            cur.append("<?%02X>" % t)
    return "\n".join(out)


def main():
    src, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    d = open(src, "rb").read()
    p = 16 + 8 + 16
    n = 0
    while p + 4 <= len(d):
        if dec(d[p:p + 4], 0x18EE) != b"FILE":
            break
        p += 4
        flag = struct.unpack_from("<I", d, p)[0] ^ 0xADBC
        p += 4
        name = dec(d[p:p + flag * 2], 0xB33F + flag).decode("utf-16-le", "replace")
        p += flag * 2
        plen = struct.unpack_from("<I", d, p)[0] ^ 0xF820
        p += 4
        path = dec(d[p:p + plen * 2], 0xF479 + plen).decode("utf-16-le", "replace")
        p += plen * 2
        comp = d[p]
        p += 1
        csize = struct.unpack_from("<I", d, p)[0] ^ 0x87BC
        dsize = struct.unpack_from("<I", d, p + 4)[0] ^ 0x87BC
        p += 12  # sizes + crc
        p += 16  # timestamps
        body = dec(d[p:p + csize], 0x2477)
        p += csize
        if comp:
            body = decompress(body)
        n += 1
        print("entry %d: %s | %s | comp=%d %d->%d" % (n, name, path, comp, csize, len(body)))
        if name == ">>>AUTOIT SCRIPT<<<":
            open(os.path.join(outdir, "script.bin"), "wb").write(body)
            txt = deassemble(body)
            open(os.path.join(outdir, "script-tokens.au3"), "w", encoding="utf-8").write(txt)
            print("  lines:", txt.count("\n") + 1)
        else:
            safe = "".join(c if c.isalnum() or c in "._-" else "_" for c in (path or name))[-80:]
            open(os.path.join(outdir, "%02d_%s" % (n, safe)), "wb").write(body)


main()
