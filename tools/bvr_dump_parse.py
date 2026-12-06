# -*- coding: utf-8 -*-
"""Parse a B5 RAM dump (RAMD*.BIN) and decode the Z5 BVR structures.

Dump layout: 512-byte header ('B5RD') + 16 MiB image of 0xC1800000.
Usage:
  python bvr_dump_parse.py RAMD1.BIN [--compare RAMD2.BIN]
"""
import struct
import sys

DUMP_BASE = 0xC1800000
DUMP_LEN = 0x01000000
HDR = 512

TRANSPORT = 0xC18E60E8          # state machine object; +1 = channel index
CHAN_TABLE = 0xC18088C8
CHAN_STRIDE = 0x68
DESC_TABLE = 0xC18A594C
DESC_STRIDE = 12
BVR_STATE = 0xC2378D40
SLOT_A = 0xC23788F8
SUBMIT = 0xC18A5ED4


class Dump:
    def __init__(self, path):
        raw = open(path, 'rb').read()
        if raw[:4] != b'B5RD':
            raise SystemExit(f'{path}: not a B5RD dump')
        self.path = path
        hdr = struct.unpack_from('<16I', raw, 0)
        self.header = hdr
        self.image = raw[HDR:HDR + DUMP_LEN]
        print(f'{path}: seq={hdr[1]} base={hdr[2]:#x} len={hdr[3]:#x} ms={hdr[4]} '
              f'diag={hdr[5]} area={hdr[6]:#x} aspect={hdr[7]:#x}')
        if len(self.image) < DUMP_LEN:
            print(f'  WARNING truncated image {len(self.image)}/{DUMP_LEN}')

    def has(self, addr, n=4):
        off = addr - DUMP_BASE
        return 0 <= off and off + n <= len(self.image)

    def u32(self, addr):
        if not self.has(addr):
            return None
        return struct.unpack_from('<I', self.image, addr - DUMP_BASE)[0]

    def u16(self, addr):
        if not self.has(addr, 2):
            return None
        return struct.unpack_from('<H', self.image, addr - DUMP_BASE)[0]

    def u8(self, addr):
        if not self.has(addr, 1):
            return None
        return self.image[addr - DUMP_BASE]

    def words(self, addr, n):
        if not self.has(addr, n * 4):
            return None
        return struct.unpack_from('<%dI' % n, self.image, addr - DUMP_BASE)

    def hexdump(self, addr, n, label):
        print(f'-- {label} @ {addr:#x}')
        if not self.has(addr, n):
            print('   outside dump')
            return
        for i in range(0, n, 16):
            chunk = self.image[addr - DUMP_BASE + i:addr - DUMP_BASE + i + 16]
            if len(chunk) < 16:
                break
            ws = struct.unpack('<4I', chunk)
            asc = ''.join(chr(c) if 32 <= c < 127 else '.' for c in chunk)
            print(f'   {addr+i:#010x} ' + ' '.join(f'{w:#010x}' for w in ws) + f'  |{asc}|')


def find_frames(dump):
    """Scan the whole dump for wire-frame candidates (magic + checksum)."""
    img = dump.image
    print('\n== wire-frame candidates (magic 55 AA / AA 55 + checksum over [4..0x1B])')
    seen = []
    for magic in (b'\x55\xaa', b'\xaa\x55'):
        start = 0
        while True:
            p = img.find(magic, start)
            if p < 0:
                break
            start = p + 1
            base = p - 4
            if base < 0 or base + 0x1C > len(img):
                continue
            length = struct.unpack_from('<H', img, base + 2)[0]
            if not (0x10 <= length <= 0x400):
                continue
            if sum(img[base + 4:base + 0x1C]) & 0xFF:
                continue
            va = DUMP_BASE + base
            if any(abs(va - x) < 0x20 for x in seen):
                continue
            seen.append(va)
            w = struct.unpack_from('<8H', img, base)
            print(f'   {va:#010x} len={length:#06x} magic={magic.hex()} words=' +
                  ' '.join(f'{x:04x}' for x in w))
    print(f'   total {len(seen)}')


def show(dump, cmp=None):
    idx = dump.u8(TRANSPORT + 1)
    print(f'\n== transport object {TRANSPORT:#x}: channel byte +1 = {idx}')
    dump.hexdump(TRANSPORT, 0x40, 'transport object')

    if idx is not None and idx < 16:
        entry = CHAN_TABLE + idx * CHAN_STRIDE
        print(f'\n== channel entry idx={idx} @ {entry:#x}')
        dump.hexdump(entry, 0x68, 'channel entry')
        drv = dump.u32(entry + 0xC)
        print(f'   driver ptr [+0xC] = {drv if drv is None else hex(drv)}')
        if drv is not None and 0xC1800000 <= drv < 0xC2800000:
            dump.hexdump(drv, 0x60, 'SIO4 driver')
            tx = dump.u32(drv + 0x28)
            txn = dump.u32(drv + 0x2C)
            rx = dump.u32(drv + 0x34)
            rxn = dump.u32(drv + 0x38)
            print(f'   TX ptr={tx if tx is None else hex(tx)} words={txn}')
            print(f'   RX ptr={rx if rx is None else hex(rx)} words={rxn}')
            if tx and txn and 0xC1800000 <= tx < 0xC2800000 and txn <= 200:
                dump.hexdump(tx, min(txn, 76) * 4, 'TX buffer')
            if rx and rxn and 0xC1800000 <= rx < 0xC2800000 and rxn <= 200:
                dump.hexdump(rx, min(rxn, 76) * 4, 'RX buffer')

    print(f'\n== command descriptors @ {DESC_TABLE:#x} (12 B/entry)')
    for i in range(24):
        a = DESC_TABLE + i * DESC_STRIDE
        if not dump.has(a, 12):
            break
        b = dump.image[a - DUMP_BASE:a - DUMP_BASE + 12]
        print(f'   cmd {i:#04x}: ' + ' '.join(f'{x:02x}' for x in b) +
              f'   svc={b[2]:02x}{b[3]:02x} len={struct.unpack_from("<H", b, 4)[0]:#06x}')

    find_frames(dump)

    dump.hexdump(BVR_STATE - 0xD0, 0x1D0, 'BVR state block 0xC2378C70..0xC2378E40')
    dump.hexdump(SLOT_A, 0x40, 'command slot A')
    dump.hexdump(SUBMIT, 0x20, 'submit struct')

    if cmp is not None:
        print('\n== differences vs', cmp.path)
        a, b = dump.image, cmp.image
        n = min(len(a), len(b))
        diff = [i for i in range(0, n, 4) if a[i:i + 4] != b[i:i + 4]]
        print(f'   {len(diff)} differing words of {n // 4}')
        # summarise contiguous ranges (word granularity)
        ranges = []
        for i in diff:
            va = DUMP_BASE + i
            if ranges and va == ranges[-1][1] + 4:
                ranges[-1][1] = va
            else:
                ranges.append([va, va])
        for lo, hi in ranges[:40]:
            print(f'   {lo:#010x}..{hi:#010x} ({(hi - lo) // 4 + 1} words)')
        print('   word-level detail (first 60):')
        for i in diff[:60]:
            va = DUMP_BASE + i
            wa = struct.unpack_from('<I', a, i)[0]
            wb = struct.unpack_from('<I', b, i)[0]
            print(f'     {va:#010x}: {wa:#010x} -> {wb:#010x}')


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    d = Dump(args[0])
    c = None
    if '--compare' in args:
        c = Dump(args[args.index('--compare') + 1])
    show(d, c)


if __name__ == '__main__':
    main()
