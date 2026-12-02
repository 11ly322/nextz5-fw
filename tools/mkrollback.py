# -*- coding: utf-8 -*-
"""Roll a Z 5 MAIN module back into a flashable bare EG1650??.BIN.

Camera-verified 2026-12-02 on a Z 5 at custom 1.99: the official whole containers
Z_5_0150.BIN / Z_5_0140.BIN are rejected with "firmware update failed", while a
bare module carrying the official 1.50 MAIN installs and the camera then reports
C 1.50.  The camera displays/compares the module's own "Ver." string, not the
file name.

File layout of an EG1650??.BIN for the Z 5 (34,610,650 B):

    MAIN module           34,603,578 B, including its own 2-byte CRC
    fixed trailer          7,070 B
    whole-file CRC-16       2 B, big-endian, over everything before it

The trailer is identical in EG165096/EG165099 except for the final CRC, so any
known-good EG1650??.BIN for the same camera can donate it.

Usage:
    python tools/mkrollback.py --main MAIN.BIN --eg EG165096.BIN -o EG165099.BIN

MAIN.BIN must be the decoded MAIN module with its own CRC still appended
(crc16 residue 0; 34,603,578 B for Z 5 C 1.50).
"""
import argparse
import hashlib
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z5fw

TRAILER = 7072


def main():
    ap = argparse.ArgumentParser(description='wrap a decoded MAIN into a rollback EG1650??.BIN')
    ap.add_argument('--main', required=True, help='decoded MAIN incl. its own CRC (crc16 residue 0)')
    ap.add_argument('--eg', required=True, help='known-good EG1650??.BIN of the same camera (trailer donor)')
    ap.add_argument('-o', '--out', required=True)
    a = ap.parse_args()

    main_data = open(a.main, 'rb').read()
    eg = open(a.eg, 'rb').read()
    if len(eg) <= TRAILER:
        raise SystemExit('reference EG file is too small')
    if len(eg) - TRAILER != len(main_data):
        raise SystemExit(f'size mismatch: EG {len(eg)} - {TRAILER} != MAIN {len(main_data)}')
    if z5fw.crc16(main_data) != 0:
        raise SystemExit('MAIN CRC residue is not zero (wrong file or truncated)')
    # refuse a trailer whose own CRC does not close the reference file
    if z5fw.crc16(eg) != 0:
        raise SystemExit('reference EG file CRC residue is not zero')

    trailer = eg[-TRAILER:-2]
    out = bytearray(main_data + trailer)
    out += struct.pack('>H', z5fw.crc16(bytes(out)))
    if z5fw.crc16(bytes(out)) != 0:
        raise SystemExit('internal error: whole-file CRC residue is not zero')

    with open(a.out, 'wb') as f:
        f.write(out)
    print(f'wrote {a.out} ({len(out)} bytes)')
    print(f'  sha256 {hashlib.sha256(out).hexdigest()}')
    print('  name it EG1650??.BIN; the camera shows the module\'s own Ver., not the file name')


if __name__ == '__main__':
    main()
