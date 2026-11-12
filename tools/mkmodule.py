# -*- coding: utf-8 -*-
"""Build a flashable bare EG module from a payload (.bi, without trailing CRC).

The camera derives the version it displays/compares from the *file name*
(EG1650??.BIN, ?? = minor version), but the module header also carries
"Ver.MM.mm.pp" at offset 0x20 -- keep both in sync.
"""
import argparse
import hashlib
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z5fw


def main():
    ap = argparse.ArgumentParser(description='build EG1650xx.BIN from a module payload')
    ap.add_argument('--payload', required=True, help='module image without the 2-byte CRC')
    ap.add_argument('--ver', required=True, help='version to write, e.g. 1.52.0')
    ap.add_argument('--patch', action='append', default=[],
                    help='module-offset:hexbytes, e.g. 1B6E10:00207047 (repeatable)')
    ap.add_argument('-o', '--out', required=True)
    a = ap.parse_args()

    p = bytearray(open(a.payload, 'rb').read())
    if len(p) < 0x40 or not p[0x20:0x2C].startswith(b'Ver.'):
        raise SystemExit('payload does not look like an EG module (no "Ver." at 0x20)')
    m = re.match(rb'(\d+)\.(\d+)\.(\d+)', p[0x24:0x2C])
    if not m:
        raise SystemExit('cannot parse current version at 0x24')
    try:
        major, minor, patch = (int(x) for x in a.ver.split('.'))
    except ValueError:
        raise SystemExit('--ver must look like 1.52.0')
    p[0x20:0x2C] = f'Ver.{major:02d}.{minor:02d}.{patch:02d}'.encode()

    for spec in a.patch:
        try:
            off_s, hex_s = spec.split(':', 1)
            off = int(off_s, 16)
            data = bytes.fromhex(hex_s)
        except ValueError:
            raise SystemExit(f'bad --patch {spec!r}, expected OFFSET:HEX')
        if off < 0 or off + len(data) > len(p):
            raise SystemExit(f'patch {spec} out of range')
        p[off:off + len(data)] = data

    out = bytes(p) + struct.pack('>H', z5fw.crc16(bytes(p)))
    if z5fw.crc16(out) != 0:
        raise SystemExit('internal error: crc residue is not zero')
    open(a.out, 'wb').write(out)
    print(f'wrote {a.out} ({len(out)} bytes)')
    print(f'  version {major:02d}.{minor:02d}.{patch:02d}  patches {len(a.patch)}')
    print(f'  sha256 {hashlib.sha256(out).hexdigest()}')


if __name__ == '__main__':
    main()
