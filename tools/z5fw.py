# -*- coding: utf-8 -*-
"""Nikon EXPEED-6 firmware container library.

Layout (all big-endian):
    file[0x00:0x14]  SHA1(body[0x20:] || K8)   -- header digest
    file[0x14:0x20]  12 unknown bytes
    file[0x20:]      body:
        body[0x00:0x20]  32 ASCII spaces
        body[0x20:0x24]  module count
        body[0x24:0x28]  directory size = 48 + 32*count
        body[0x28:0x30]  8 zero bytes
        body[0x30:...]   count * {name[16], offset:u32, length:u32, 8 zero}
        modules are back to back, each ends with big-endian CRC16
        body[-16:-14]    package CRC16, then 14 zero bytes

CRC is CRC-16/CCITT-FALSE (poly 0x1021, init 0, no reflection, no xorout).
A stored CRC satisfies crc16(data_with_crc) == 0.

The body is XOR-masked from local index 0x20 onward:
    plain[i] = cipher[i] ^ T1[i & 0xFF] ^ T2[(i >> 8) & 0xFF] ^ T3[(i >> 16) & 0xFF]
with a 16 MiB period.  The header and the 32 spaces are plaintext.
"""
import json
import struct

HEADER = 0x20
BODY_HDR = 0x20
DIR_BASE = 0x30


def crc16(data, crc=0):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def load_key(path):
    raw = json.load(open(path, 'r', encoding='utf-8'))
    key = {'scheme': raw.get('scheme', ''), 'period': raw.get('period_bytes', 1 << 24)}
    for name in ('T1', 'T2', 'T3'):
        key[name] = bytes.fromhex(raw[name])
        if len(key[name]) != 256:
            raise ValueError(f'{name} must be 256 bytes')
    return key


def crypt(data, key):
    """Symmetric body mask.  data must start at file offset 0x20."""
    t1, t2, t3 = key['T1'], key['T2'], key['T3']
    out = bytearray(data)
    for i in range(BODY_HDR, len(out)):
        out[i] ^= t1[i & 0xFF] ^ t2[(i >> 8) & 0xFF] ^ t3[(i >> 16) & 0xFF]
    return bytes(out)


def parse(body):
    """Return the module directory of a plaintext body."""
    count, dsize = struct.unpack_from('>II', body, BODY_HDR)
    if dsize != 48 + 32 * count:
        raise ValueError(f'bad directory size {dsize} for count {count}')
    mods = []
    for i in range(count):
        p = DIR_BASE + 32 * i
        name = body[p:p + 16].split(b'\0', 1)[0].decode('latin1')
        off, length = struct.unpack_from('>II', body, p + 16)
        mods.append({'name': name, 'offset': off, 'length': length})
    return mods


def verify(body):
    """Return a list of problems; empty list means the body is consistent."""
    errs = []
    if len(body) < 0x40:
        return ['body too short']
    if body[:BODY_HDR] != b' ' * BODY_HDR:
        errs.append('space label missing')
    try:
        mods = parse(body)
    except ValueError as e:
        return [str(e)]
    if body[-14:] != bytes(14):
        errs.append('tail is not 14 zero bytes')
    if crc16(body) != 0:
        errs.append(f'package crc mismatch (crc16={crc16(body):#06x})')
    for m in mods:
        blob = body[m['offset']:m['offset'] + m['length']]
        if len(blob) != m['length']:
            errs.append(f"{m['name']}: truncated")
        elif crc16(blob) != 0:
            errs.append(f"{m['name']}: module crc mismatch")
    return errs


def decrypt_file(path, keypath):
    """Return (header20, plaintext_body)."""
    blob = open(path, 'rb').read()
    if len(blob) < 0x40:
        raise ValueError('file too short')
    return blob[:HEADER], crypt(blob[HEADER:], load_key(keypath))


def encrypt_body(body, key):
    if crc16(body) != 0:
        raise ValueError('body crc must be zero before encryption')
    return crypt(body, key)


def read_header(path):
    return open(path, 'rb').read(HEADER)
