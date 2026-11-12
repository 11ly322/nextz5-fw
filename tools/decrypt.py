# -*- coding: utf-8 -*-
"""Decrypt a Nikon firmware container into a plaintext image (header + body)."""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z5fw


def main():
    ap = argparse.ArgumentParser(description='decrypt Nikon EXPEED-6 firmware container')
    ap.add_argument('image', help='official firmware .bin')
    ap.add_argument('-o', '--out', help='output .dec (default: <image>.dec)')
    ap.add_argument('-k', '--key', default=os.path.join(os.path.dirname(__file__), '..', 'keys',
                                                        'z5_xor_tables.json'))
    a = ap.parse_args()
    hdr, body = z5fw.decrypt_file(a.image, a.key)
    out = a.out or (a.image + '.dec')
    with open(out, 'wb') as f:
        f.write(hdr + body)
    errs = z5fw.verify(body)
    print(f'wrote {out} ({len(hdr) + len(body)} bytes)')
    for m in z5fw.parse(body):
        print(f"  {m['name']:<18} off={m['offset']:#08x} len={m['length']:#08x}")
    print('verify:', 'OK' if not errs else errs)


if __name__ == '__main__':
    main()
