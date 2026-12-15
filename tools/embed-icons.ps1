# Embeds the icons listed in #AutoIt3Wrapper_Res_Icon_Add into the exe, in order, as groups 201, 202, ...
# Does what AutoIt3Wrapper does, without needing it.
# Usage: .\tools\embed-icons.ps1 <Firemin.au3> <exe>
param([Parameter(Mandatory)] [string]$Script, [Parameter(Mandatory)] [string]$Exe)
$ErrorActionPreference = 'Stop'

Add-Type @'
using System;
using System.IO;
using System.Runtime.InteropServices;
public static class IconRes {
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern IntPtr BeginUpdateResource(string file, bool deleteExisting);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool UpdateResource(IntPtr h, IntPtr type, IntPtr name, ushort lang, byte[] data, uint size);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool EndUpdateResource(IntPtr h, bool discard);

    // icons: .ico paths; firstGroup: first group id; firstIcon: first free RT_ICON id
    public static int Embed(string exe, string[] icons, int firstGroup, int firstIcon, ushort lang) {
        IntPtr h = BeginUpdateResource(exe, false);
        if (h == IntPtr.Zero) throw new Exception("BeginUpdateResource " + Marshal.GetLastWin32Error());
        int iconId = firstIcon;
        for (int g = 0; g < icons.Length; g++) {
            byte[] ico = File.ReadAllBytes(icons[g]);
            int count = BitConverter.ToUInt16(ico, 4);
            MemoryStream grp = new MemoryStream();
            BinaryWriter w = new BinaryWriter(grp);
            w.Write((ushort)0); w.Write((ushort)1); w.Write((ushort)count);
            for (int i = 0; i < count; i++) {
                int e = 6 + i * 16;
                int size = BitConverter.ToInt32(ico, e + 8);
                int off = BitConverter.ToInt32(ico, e + 12);
                byte[] img = new byte[size];
                Array.Copy(ico, off, img, 0, size);
                if (!UpdateResource(h, (IntPtr)3, (IntPtr)iconId, lang, img, (uint)size))
                    throw new Exception("RT_ICON " + iconId + " erro " + Marshal.GetLastWin32Error());
                w.Write(ico, e, 12);          // width, height, colours, reserved, planes, bits, size
                w.Write((ushort)iconId);
                iconId++;
            }
            byte[] gb = grp.ToArray();
            if (!UpdateResource(h, (IntPtr)14, (IntPtr)(firstGroup + g), lang, gb, (uint)gb.Length))
                throw new Exception("RT_GROUP_ICON " + (firstGroup + g) + " erro " + Marshal.GetLastWin32Error());
        }
        if (!EndUpdateResource(h, false)) throw new Exception("EndUpdateResource " + Marshal.GetLastWin32Error());
        return iconId - firstIcon;
    }
}
'@

$base = Split-Path -Parent (Resolve-Path $Script)
$icons = @(Select-String -LiteralPath $Script -Pattern '^#AutoIt3Wrapper_Res_Icon_Add=([^;\t]+)' |
    ForEach-Object { Join-Path $base $_.Matches[0].Groups[1].Value.Trim() })
foreach ($i in $icons) { if (-not (Test-Path $i)) { throw "icon not found: $i" } }
# RT_ICON ids start at 1000, clear of the icons Aut2Exe already added (group 99)
$n = [IconRes]::Embed((Resolve-Path $Exe).Path, $icons, 201, 1000, 2057)
"{0} icon groups (201-{1}), {2} images" -f $icons.Count, (200 + $icons.Count), $n
