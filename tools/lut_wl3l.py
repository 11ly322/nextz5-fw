"""WL3L: a small binary 3D-LUT container for the Z5 in-camera LUT work.

Header (little-endian, 22 bytes):
    +0x00  'W' 'L' '3' 'L'
    +0x04  u16 version = 1
    +0x06  u16 size (2..65)
    +0x08  u16 domain_min[3]  (0..65535)
    +0x0E  u16 domain_max[3]  (0..65535)
    +0x14  u16 reserved = 0
    +0x16  size^3 * 3 * u16, red channel fastest

This tool only produces/validates the container and converts a .cube subset.
It does not touch a camera and does not implement the camera-side parser.
"""
import argparse
import math
import pathlib
import struct
import sys

MAGIC = b'WL3L'
VERSION = 1
MAX_SIZE = 65
HEADER_BYTES = 22


def pack_wl3l(size, dmin=(0, 0, 0), dmax=(65535, 65535, 65535), payload=b''):
    if not 2 <= size <= MAX_SIZE:
        raise ValueError('size must be 2..65')
    if len(dmin) != 3 or len(dmax) != 3:
        raise ValueError('domain must have 3 components')
    for lo, hi in zip(dmin, dmax):
        if not (0 <= lo < hi <= 65535):
            raise ValueError('domain must satisfy 0 <= min < max <= 65535')
    want = size ** 3 * 3 * 2
    if len(payload) != want:
        raise ValueError(f'payload length {len(payload)} != {want}')
    head = (MAGIC
            + struct.pack('<HH', VERSION, size)
            + struct.pack('<HHH', *dmin)
            + struct.pack('<HHH', *dmax)
            + struct.pack('<H', 0))
    assert len(head) == HEADER_BYTES
    return head + payload


def read_wl3l(path):
    data = pathlib.Path(path).read_bytes()
    if len(data) < HEADER_BYTES:
        raise ValueError('file shorter than header')
    if data[:4] != MAGIC:
        raise ValueError('bad magic')
    version, size = struct.unpack_from('<HH', data, 4)
    if version != VERSION:
        raise ValueError(f'bad version {version}')
    if not 2 <= size <= MAX_SIZE:
        raise ValueError(f'bad size {size}')
    dmin = struct.unpack_from('<HHH', data, 8)
    dmax = struct.unpack_from('<HHH', data, 14)
    reserved = struct.unpack_from('<H', data, 20)[0]
    if reserved != 0:
        raise ValueError('reserved must be 0')
    for lo, hi in zip(dmin, dmax):
        if not lo < hi:
            raise ValueError('domain must be strictly increasing')
    want = size ** 3 * 3 * 2
    if len(data) != HEADER_BYTES + want:
        raise ValueError(f'file length {len(data)} != {HEADER_BYTES + want}')
    return size, dmin, dmax, data[HEADER_BYTES:]


def u16_table(size, fn):
    """fn(r, g, b) -> (r, g, b) in 0..65535; payload order red fastest."""
    out = bytearray()
    for b in range(size):
        for g in range(size):
            for r in range(size):
                out += struct.pack('<HHH', *fn(r, g, b))
    return bytes(out)


def identity(size):
    last = size - 1

    def fn(r, g, b):
        return (round(r * 65535 / last), round(g * 65535 / last), round(b * 65535 / last))

    return pack_wl3l(size, payload=u16_table(size, fn))


def swap_rb(size):
    def fn(r, g, b):
        return (round(b * 65535 / (size - 1)), round(g * 65535 / (size - 1)),
                round(r * 65535 / (size - 1)))

    return pack_wl3l(size, payload=u16_table(size, fn))


def invert(size):
    def fn(r, g, b):
        return (65535 - round(r * 65535 / (size - 1)),
                65535 - round(g * 65535 / (size - 1)),
                65535 - round(b * 65535 / (size - 1)))

    return pack_wl3l(size, payload=u16_table(size, fn))


def resample3d(size_src, data, size_dst):
    """Trilinear resample of a size_src^3 RGB table (red fastest) to size_dst."""
    if size_dst == size_src:
        return data
    ns, nd = size_src, size_dst
    last = nd - 1
    scale = (ns - 1) / last if last else 0.0

    def at(r, g, b):
        return data[(b * ns + g) * ns + r]

    out = []
    for bi in range(nd):
        bz = bi * scale
        b0 = min(int(bz), ns - 1)
        b1 = min(b0 + 1, ns - 1)
        fb = bz - b0
        for gi in range(nd):
            gy = gi * scale
            g0 = min(int(gy), ns - 1)
            g1 = min(g0 + 1, ns - 1)
            fg = gy - g0
            for ri in range(nd):
                rx = ri * scale
                r0 = min(int(rx), ns - 1)
                r1 = min(r0 + 1, ns - 1)
                fr = rx - r0
                c000, c100 = at(r0, g0, b0), at(r1, g0, b0)
                c010, c110 = at(r0, g1, b0), at(r1, g1, b0)
                c001, c101 = at(r0, g0, b1), at(r1, g0, b1)
                c011, c111 = at(r0, g1, b1), at(r1, g1, b1)
                vals = []
                for k in range(3):
                    c00 = c000[k] * (1 - fr) + c100[k] * fr
                    c10 = c010[k] * (1 - fr) + c110[k] * fr
                    c01 = c001[k] * (1 - fr) + c101[k] * fr
                    c11 = c011[k] * (1 - fr) + c111[k] * fr
                    c0 = c00 * (1 - fg) + c10 * fg
                    c1 = c01 * (1 - fg) + c11 * fg
                    vals.append(c0 * (1 - fb) + c1 * fb)
                out.append(tuple(vals))
    return out


def parse_cube(path, size_dst=None):
    """Parse the subset used by the project: 3D size, domain min/max, title, data.

    size_dst resamples to another grid (the camera accepts 17 and below); None keeps the
    cube's own size."""
    size = None
    dmin = None
    dmax = None
    data = []
    for lineno, raw in enumerate(pathlib.Path(path).read_text(encoding='utf-8', errors='replace').splitlines(), 1):
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        key = parts[0].upper()
        if key == 'TITLE':
            continue
        if key == 'LUT_3D_SIZE':
            if size is not None or len(parts) != 2:
                raise ValueError(f'line {lineno}: bad LUT_3D_SIZE')
            size = int(parts[1])
            if not 2 <= size <= MAX_SIZE:
                raise ValueError(f'line {lineno}: size out of range')
        elif key in ('DOMAIN_MIN', 'DOMAIN_MAX'):
            if len(parts) != 4:
                raise ValueError(f'line {lineno}: {key} needs 3 values')
            vals = tuple(float(x) for x in parts[1:])
            if any(not 0.0 <= x <= 1.0 for x in vals):
                raise ValueError(f'line {lineno}: domain outside 0..1')
            if key == 'DOMAIN_MIN':
                dmin = vals
            else:
                dmax = vals
        elif key == 'LUT_1D_SIZE':
            raise ValueError(f'line {lineno}: 1D LUT not supported')
        else:
            if len(parts) != 3:
                raise ValueError(f'line {lineno}: data line needs 3 values')
            try:
                vals = tuple(float(x) for x in parts)
            except ValueError:
                raise ValueError(f'line {lineno}: bad number') from None
            if any(not 0.0 <= x <= 1.0 for x in vals):
                raise ValueError(f'line {lineno}: value outside 0..1')
            data.append(vals)

    if size is None:
        raise ValueError('missing LUT_3D_SIZE')
    want = size ** 3
    if len(data) != want:
        raise ValueError(f'data lines {len(data)} != {want}')
    lo = tuple(0 if dmin is None else round(x * 65535) for x in (dmin or (0.0, 0.0, 0.0)))
    hi = tuple(65535 if dmax is None else round(x * 65535) for x in (dmax or (1.0, 1.0, 1.0)))
    for a, b in zip(lo, hi):
        if not a < b:
            raise ValueError('empty domain after quantization')

    if size_dst is not None:
        if not 2 <= size_dst <= MAX_SIZE:
            raise ValueError(f'target size {size_dst} out of range 2..{MAX_SIZE}')
        data = resample3d(size, data, size_dst)
        size = size_dst
    payload = bytearray()
    for r, g, b in data:
        payload += struct.pack('<HHH', round(r * 65535), round(g * 65535), round(b * 65535))
    return pack_wl3l(size, lo, hi, bytes(payload))


def cmd_info(args):
    size, dmin, dmax, payload = read_wl3l(args.file)
    print(f'magic WL3L version 1 size {size}')
    print(f'domain min {dmin} max {dmax}')
    print(f'payload {len(payload)} bytes, samples {size ** 3}')


def main(argv=None):
    ap = argparse.ArgumentParser(description='build/inspect WL3L 3D LUTs')
    sub = ap.add_subparsers(dest='cmd', required=True)

    for name in ('identity', 'swap-rb', 'invert'):
        p = sub.add_parser(name)
        p.add_argument('--size', type=int, default=17)
        p.add_argument('-o', '--out', required=True)

    p = sub.add_parser('from-cube')
    p.add_argument('--cube', required=True)
    p.add_argument('--size', type=int, default=None,
                   help='resample to this cube size (camera: 17, or 9/5/3/2)')
    p.add_argument('-o', '--out', required=True)

    p = sub.add_parser('info')
    p.add_argument('file')

    args = ap.parse_args(argv)
    if args.cmd == 'info':
        cmd_info(args)
        return 0
    if args.cmd == 'from-cube':
        blob = parse_cube(args.cube, args.size)
    elif args.cmd == 'identity':
        blob = identity(args.size)
    elif args.cmd == 'swap-rb':
        blob = swap_rb(args.size)
    else:
        blob = invert(args.size)
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_bytes(blob)
    print(f'wrote {args.out} ({len(blob)} bytes)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
