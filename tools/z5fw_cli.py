# -*- coding: utf-8 -*-
"""Shared CLI for the z5fw container tools.

`tools/decrypt.py` and `tools/verify.py` are thin wrappers around the two
commands defined here, so the command lines documented in README stay valid
while the argument parsing and module listing live in one place.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z5fw

DEFAULT_KEY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'masks',
                           'z5_xor_tables.json')


def print_modules(body):
    for m in z5fw.parse(body):
        print(f"  {m['name']:<18} off={m['offset']:#08x} len={m['length']:#08x}")


def decrypt(argv=None):
    ap = argparse.ArgumentParser(prog='decrypt.py',
                                 description='decrypt Nikon EXPEED-6 firmware container')
    ap.add_argument('image', help='official firmware .bin')
    ap.add_argument('-o', '--out', help='output .dec (default: <image>.dec)')
    ap.add_argument('-k', '--key', default=DEFAULT_KEY,
                    help='XOR mask table (default: masks/z5_xor_tables.json)')
    a = ap.parse_args(argv)
    hdr, body = z5fw.decrypt_file(a.image, a.key)
    out = a.out or (a.image + '.dec')
    with open(out, 'wb') as f:
        f.write(hdr + body)
    errs = z5fw.verify(body)
    print(f'wrote {out} ({len(hdr) + len(body)} bytes)')
    print_modules(body)
    print('verify:', 'OK' if not errs else errs)
    return 0


def verify(argv=None):
    ap = argparse.ArgumentParser(prog='verify.py',
                                 description='verify container / plaintext body')
    ap.add_argument('image')
    ap.add_argument('-k', '--key', default=DEFAULT_KEY,
                    help='XOR mask table (default: masks/z5_xor_tables.json)')
    ap.add_argument('--plain', action='store_true', help='input is header20+plaintext body')
    a = ap.parse_args(argv)
    blob = open(a.image, 'rb').read()
    body = blob[0x20:] if a.plain else z5fw.crypt(blob[0x20:], z5fw.load_key(a.key))
    errs = z5fw.verify(body)
    print(f'{a.image}: {len(blob)} bytes')
    print_modules(body)
    print('RESULT:', 'OK' if not errs else 'FAIL')
    for e in errs:
        print('  -', e)
    return 0 if not errs else 1


COMMANDS = {'decrypt': decrypt, 'verify': verify}


def main(command, argv=None):
    return COMMANDS[command](argv)
