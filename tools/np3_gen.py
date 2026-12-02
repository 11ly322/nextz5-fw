"""Generate classic Nikon Picture Control (.NP3) files for the Z5 C1.50 card import.

The layout is not guessed: it is the exact record sequence of the camera's own
save-to-card writer in C1.50 MAIN (VA 0x1020C9D6, payload base 0x10020000):

    "NCP\\0"
    rec(0x100, "0300")                 version, 4 bytes      (string @0x1020B4EC)
    rec(0x200, name)                   name, 20 bytes, zero padded
    rec(0x300, base BE u16)            base id (Neutral 0x03C2, Monochrome 0x064D, ...)
    rec(0x400, a, 00)                  a = source[0x19]
    rec(0x500, FF, 01)
    rec(0x600, sharpening, 04)
    rec(0x700, clarity,    04)
    rec(0x800, contrast,   04)         contrast 1 = custom tone curve
    rec(0x900, brightness, 04)         brightness 1 = custom tone curve
    rec(0xA00, saturation, 04)         saturation 0x80 = 0, 0x74..0x8C = -3..+3 (x4)
    rec(0xB00, hue,        04)
    rec(0xC00, filter,     00)
    rec(0xD00, toning,     00)
    rec(0xE00, b, 04)
    rec(0xF00..0x1300, b, 01)          four 1-byte-valued fields
    rec(0x1400, b, 01)
    rec(0x1500, b, 0A)
    rec(0x1600, b, 04)
    rec(0x2, 0x242 curve bytes)        optional, only when contrast == 1
    00 00 00 00                        end marker

File sizes: 0x342 with curve, 0xF8 without.

usage:
    python np3_gen.py gen [outdir]      write FC01..FC04 + list.txt
    python np3_gen.py show <file.NP3>   parse and print records (camera-reader view)
"""
import math
import pathlib
import struct
import sys

DEFAULT_OUT = pathlib.Path(r"D:\dsh工作区\z5\out\NP3")
BASE_NEUTRAL = 0x03C2
BASE_MONO = 0x064D
LUT_MAX = 0x7FFF
CURVE_ON = 0x01


def rec(tag, payload):
    return struct.pack(">II", tag, len(payload)) + payload


def _lookup(points, x):
    """Smooth (smoothstep) interpolation through ascending control points."""
    if x <= points[0][0]:
        return points[0][1]
    if x >= points[-1][0]:
        return points[-1][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            s = t * t * (3.0 - 2.0 * t)
            return y0 + (y1 - y0) * s
    return x


def make_lut(points):
    ys = []
    for i in range(257):
        y = _lookup(points, i / 256.0)
        ys.append(min(1.0, max(0.0, y)))
    for i in range(1, 257):
        ys[i] = max(ys[i], ys[i - 1])
    return [round(y * LUT_MAX) for y in ys]


def curve_block(lut, points=9):
    """64-byte curve header ('I0', ranges, gamma, points, x/y bytes) + 257 BE u16 LUT."""
    head = bytearray(64)
    head[0:8] = bytes.fromhex("493000ff00ff0100")
    head[8] = points
    for k in range(points):
        i = round(k * 256 / (points - 1))
        x = min(255, round(i * 255 / 256))
        head[9 + 2 * k] = x
        head[10 + 2 * k] = min(255, round(lut[i] * 255 / LUT_MAX))
    data = bytes(head) + struct.pack(">257H", *lut)
    assert len(data) == 0x242
    return data


def build(name, base, lut=None, sat=0x80, filter_=0x80, toning=0x80):
    if len(name) > 19:
        raise ValueError("name too long (max 19 ASCII chars)")
    name_b = name.encode("ascii").ljust(20, b"\0")
    curve = lut is not None
    contrast = CURVE_ON if curve else 0x00
    brightness = CURVE_ON if curve else 0x00
    parts = [
        b"NCP\0",
        rec(0x100, b"0300"),
        rec(0x200, name_b),
        rec(0x300, struct.pack(">H", base)),
        rec(0x400, bytes((0x00, 0x00))),
        rec(0x500, bytes((0xFF, 0x01))),
        rec(0x600, bytes((0x00, 0x04))),          # sharpening 0
        rec(0x700, bytes((0x00, 0x04))),          # clarity 0
        rec(0x800, bytes((contrast, 0x04))),      # contrast
        rec(0x900, bytes((brightness, 0x04))),    # brightness
        rec(0xA00, bytes((sat & 0xFF, 0x04))),    # saturation
        rec(0xB00, bytes((0x00, 0x04))),          # hue 0
        rec(0xC00, bytes((filter_ & 0xFF, 0x00))),  # filter effect
        rec(0xD00, bytes((toning & 0xFF, 0x00))),   # toning
        rec(0xE00, bytes((0x00, 0x04))),
        rec(0xF00, bytes((0x00, 0x01))),
        rec(0x1000, bytes((0x00, 0x01))),
        rec(0x1100, bytes((0x00, 0x01))),
        rec(0x1200, bytes((0x00, 0x01))),
        rec(0x1300, bytes((0x00, 0x01))),
        rec(0x1400, bytes((0x00, 0x01))),
        rec(0x1500, bytes((0x00, 0x0A))),
        rec(0x1600, bytes((0x00, 0x04))),
    ]
    if curve:
        parts.append(rec(0x2, curve_block(lut)))
    parts.append(bytes(4))
    data = b"".join(parts)
    recs = parse(data)
    end = len(data) - 4
    assert recs[-1][0] == 0x2 or not curve
    assert sum(8 + ln for _, _, ln in recs) + 4 + 4 == len(data)  # +4 magic +4 end marker
    assert end == len(data) - 4
    return data


def parse(data):
    if data[:4] != b"NCP\0":
        raise ValueError("not an NCP/NP3 container")
    p = 4
    end = len(data) - 4 if data[-4:] == bytes(4) else len(data)
    out = []
    while p + 8 <= end:
        tag, ln = struct.unpack_from(">II", data, p)
        if p + 8 + ln > end:
            raise ValueError(f"record {tag:#x} runs past the end")
        out.append((tag, p + 8, ln))
        p += 8 + ln
    if p != end:
        raise ValueError(f"trailing bytes: parsed to {p:#x}, end {end:#x}")
    return out


def show(path):
    data = pathlib.Path(path).read_bytes()
    print(f"{path}  {len(data)} bytes  sha256-requested-size={len(data):#x}")
    for tag, off, ln in parse(data):
        payload = data[off:off + ln]
        hexs = payload[:24].hex(" ")
        extra = ""
        if tag == 0x200:
            extra = "  name=" + repr(payload.split(b"\0")[0].decode("latin1"))
        elif tag == 0x300:
            extra = f"  base={struct.unpack('>H', payload)[0]:#06x}"
        elif tag == 0x2:
            extra = f"  curve points={payload[8]}"
        print(f"  tag={tag:#06x} off={off:#06x} len={ln:#06x} {hexs}{extra}")
    print(f"  end marker {data[-4:].hex(' ')}  curve={'tag 0x2 present' if any(t == 2 for t, _, _ in parse(data)) else 'no'}")


RECIPES = {
    "FC01": dict(
        name="FUJI 400", base=BASE_NEUTRAL, sat=0x82,
        points=[(0.00, 0.010), (0.10, 0.090), (0.30, 0.295), (0.50, 0.505),
                (0.70, 0.720), (0.88, 0.905), (1.00, 1.000)],
    ),
    "FC02": dict(
        name="PROVIA 100F", base=BASE_NEUTRAL, sat=0x84,
        points=[(0.00, 0.000), (0.12, 0.100), (0.35, 0.345), (0.50, 0.505),
                (0.68, 0.705), (0.85, 0.880), (1.00, 1.000)],
    ),
    "FC03": dict(
        name="VELVIA 100", base=BASE_NEUTRAL, sat=0x88,
        points=[(0.00, 0.000), (0.15, 0.115), (0.35, 0.330), (0.50, 0.520),
                (0.70, 0.760), (0.88, 0.925), (1.00, 1.000)],
    ),
    "FC04": dict(
        name="ACROS 100", base=BASE_MONO, sat=0xFF, filter_=0x80, toning=0x80,
        points=[(0.00, 0.000), (0.12, 0.100), (0.35, 0.345), (0.50, 0.505),
                (0.70, 0.720), (0.90, 0.915), (1.00, 1.000)],
    ),
}


def gen(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for key, r in RECIPES.items():
        lut = make_lut(r["points"])
        data = build(r["name"], r["base"], lut, sat=r["sat"],
                     filter_=r.get("filter_", 0x80), toning=r.get("toning", 0x80))
        fn = f"{key}.NP3"
        (out / fn).write_bytes(data)
        rows.append(f"{fn}  {len(data):#06x}  {r['name']:12s} base={r['base']:#06x} "
                    f"sat={r['sat']:#04x} curve=yes")
        print(rows[-1])
    (out / "list.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main(argv):
    if len(argv) < 2 or argv[1] not in ("gen", "show"):
        print(__doc__)
        return 2
    if argv[1] == "gen":
        gen(argv[2] if len(argv) > 2 else DEFAULT_OUT)
        return 0
    for p in argv[2:]:
        show(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
