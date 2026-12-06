"""Print the BVR transport object and its request structure from a B5RD RAM dump.

Dump layout: 512-byte header + 16 MiB of 0xC1800000.
Usage: python bvr_struct_dump.py <RAMD.bin>
"""
import struct
import sys

DUMP_BASE = 0xC1800000
HDR = 512
TRANSPORT = 0xC18E60E8
WORK = 0xC23782D0
CHAN_TABLE = 0xC18088C8


def main(path: str) -> int:
    raw = open(path, 'rb').read()
    if raw[:4] != b'B5RD':
        raise SystemExit(f'{path}: not a B5RD dump')
    img = raw[HDR:]
    hdr = struct.unpack_from('<8I', raw, 0)
    print(f'header: seq={hdr[1]} base={hdr[2]:#x} len={hdr[3]:#x} ms={hdr[4]}')

    def w(va: int, n: int = 1):
        off = va - DUMP_BASE
        return struct.unpack_from('<%dI' % n, img, off)

    print('\n== transport 0xC18E60E8 ==')
    ws = w(TRANSPORT, 12)
    for i, v in enumerate(ws):
        print(f'  +{i*4:#04x} = {v:#010x}')

    req = ws[1]
    print(f'\n== request [{TRANSPORT:#x}+4] = {req:#010x} ==')
    if 0xC1800000 <= req < 0xC2800000:
        rws = w(req, 16)
        for i, v in enumerate(rws):
            print(f'  +{i*4:#04x} = {v:#010x}')
        fb = rws[2]
        sb = rws[3]
        print(f'  frame buffer  [+8]  = {fb:#010x}')
        print(f'  second buffer [+C]  = {sb:#010x}')
        if 0xC1800000 <= fb < 0xC2800000:
            print('  frame words:', ' '.join(f'{v:04x}' for v in w(fb, 12)))
        if 0xC1800000 <= sb < 0xC2800000:
            print('  second words:', ' '.join(f'{v:04x}' for v in w(sb, 12)))

    print('\n== work item 0xC23782D0 ==')
    ws = w(WORK, 12)
    for i, v in enumerate(ws):
        print(f'  +{i*4:#04x} = {v:#010x}')

    print('\n== channel item ==')
    ch = raw[HDR + TRANSPORT - DUMP_BASE + 1]
    ci = CHAN_TABLE + ch * 0x68
    print(f'  channel byte = {ch}, item = {ci:#010x}')
    if 0xC1800000 <= ci < 0xC2800000:
        for i, v in enumerate(w(ci, 26)):
            print(f'  +{i*4:#04x} = {v:#010x}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1]))
