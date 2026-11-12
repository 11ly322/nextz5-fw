# -*- coding: utf-8 -*-
"""Read-only verification of a Nikon firmware container or a plaintext body."""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z5fw


def main():
    ap = argparse.ArgumentParser(description='verify container / plaintext body')
    ap.add_argument('image')
    ap.add_argument('-k', '--key', default=os.path.join(os.path.dirname(__file__), '..', 'keys',
                                                        'z5_xor_tables.json'))
    ap.add_argument('--plain', action='store_true', help='input is header20+plaintext body')
    a = ap.parse_args()
    blob = open(a.image, 'rb').read()
    body = blob[0x20:] if a.plain else z5fw.crypt(blob[0x20:], z5fw.load_key(a.key))
    errs = z5fw.verify(body)
    print(f'{a.image}: {len(blob)} bytes')
    for m in z5fw.parse(body):
        print(f"  {m['name']:<18} off={m['offset']:#08x} len={m['length']:#08x}")
    print('RESULT:', 'OK' if not errs else 'FAIL')
    for e in errs:
        print('  -', e)
    raise SystemExit(0 if not errs else 1)


if __name__ == '__main__':
    main()
