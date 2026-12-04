"""Nine practical in-camera LUT looks for the Z5 card module.

Each look is a smooth RGB -> RGB function evaluated on a 17^3 grid and packed as
a WL3L v1 file (A:\\LUT\\<slot>.WL3L, slot 1..9 = the module's LUT mode).

The module rebuilds a 33^3 YCbCr table from it at load time, so the look is
applied in RGB after the camera's own JPEG processing, like a .cube look.

usage:
  python tools/lut_presets.py gen --out-dir presets/lut
  python lut_presets.py list
"""
import argparse
import pathlib
import sys

import lut_wl3l

SIZE = 17


def clamp01(v):
    return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v


def luma(rgb):
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def smooth(v):
    return v * v * (3.0 - 2.0 * v)


def curve(rgb, k):
    """Local contrast around 0.5; 0 keeps the value, 1 is a full S curve."""
    return [c + k * (smooth(c) - c) for c in rgb]


def levels(rgb, lo, hi):
    return [lo + c * (hi - lo) for c in rgb]


def gamma(rgb, g):
    return [c ** (1.0 / g[i]) for i, c in enumerate(rgb)]


def split(rgb, shadow, highlight):
    y = luma(rgb)
    ws = max(0.0, 1.0 - y / 0.5) ** 2
    wh = max(0.0, (y - 0.5) / 0.5) ** 2
    return [c + shadow[i] * ws + highlight[i] * wh for i, c in enumerate(rgb)]


def saturate(rgb, s):
    y = luma(rgb)
    return [y + (c - y) * s for c in rgb]


def vibrance(rgb, k):
    sat0 = max(rgb) - min(rgb)
    return saturate(rgb, 1.0 + k * (1.0 - sat0))


LOOKS = [
    dict(slot=1, key='film', zh='经典胶片', en='FILM',
         note='暖高光、青绿暗部、强对比，通用',
         contrast=0.40, lo=0.014, hi=0.990,
         shadow=(-0.012, 0.020, 0.025), highlight=(0.080, 0.030, -0.040),
         sat=1.10, vib=0.25),
    dict(slot=2, key='cinema', zh='电影青橙', en='CINEMA',
         note='青蓝暗部 + 暖橙高光，影视感',
         contrast=0.42, lo=0.005, hi=1.0,
         shadow=(-0.080, 0.010, 0.140), highlight=(0.110, 0.035, -0.110),
         sat=0.88, vib=0.05, gamma=(0.99, 1.00, 0.97)),
    dict(slot=3, key='japan', zh='日系清透', en='JAPAN',
         note='大幅提亮、低对比、淡青绿，人像/日常',
         contrast=-0.32, lo=0.110, hi=1.03,
         shadow=(0.000, 0.010, 0.020), highlight=(0.010, 0.020, 0.040),
         sat=0.70, vib=0.0, gamma=(1.10, 1.10, 1.10)),
    dict(slot=4, key='portrait', zh='人像柔光', en='PORTRAIT',
         note='奶油肤色、暖高光、提亮低反差',
         contrast=0.02, lo=0.030, hi=1.0,
         shadow=(0.000, 0.000, 0.012), highlight=(0.100, 0.040, -0.030),
         sat=1.05, vib=0.08, gamma=(1.10, 1.00, 0.930)),
    dict(slot=5, key='land', zh='风光浓郁', en='LAND',
         note='强对比、高饱和、蓝天绿植更浓',
         contrast=0.48, lo=0.000, hi=1.0,
         shadow=(0.000, 0.010, 0.020), highlight=(-0.050, -0.015, 0.060),
         sat=1.50, vib=0.22, gamma=(0.97, 0.99, 1.02)),
    dict(slot=6, key='vintage', zh='复古暖调', en='VINTAGE',
         note='琥珀/棕调、褪色黑位、低饱和',
         contrast=-0.16, lo=0.150, hi=0.930,
         shadow=(0.070, 0.025, -0.050), highlight=(0.090, 0.045, -0.070),
         sat=0.45, vib=0.0, gamma=(1.12, 1.00, 0.850)),
    dict(slot=7, key='cool', zh='冷峻蓝调', en='COOL',
         note='强蓝调、低饱和、压暗，夜景/阴天',
         contrast=0.30, lo=0.030, hi=1.0,
         shadow=(-0.035, 0.012, 0.140), highlight=(-0.030, 0.000, 0.050),
         sat=0.65, vib=0.0, gamma=(0.85, 0.92, 1.10)),
    dict(slot=8, key='mono', zh='黑白经典', en='MONO',
         note='中性黑白（YCbCr 去色）+ 高对比',
         contrast=0.45, lo=0.000, hi=1.0,
         shadow=(0.0, 0.0, 0.0), highlight=(0.0, 0.0, 0.0),
         sat=0.0, vib=0.0),
    dict(slot=9, key='matte', zh='哑光褪色', en='MATTE',
         note='重抬黑位、收高光、中性低饱和，街拍/胶片感',
         contrast=-0.28, lo=0.175, hi=0.875,
         shadow=(0.000, 0.000, 0.000), highlight=(0.000, 0.000, 0.000),
         sat=0.50, vib=0.0),
]


def apply_look(rgb, spec):
    c = curve(rgb, spec['contrast'])
    c = levels(c, spec['lo'], spec['hi'])
    g = spec.get('gamma')
    if g:
        c = gamma(c, g)
    c = split(c, spec['shadow'], spec['highlight'])
    c = saturate(c, spec['sat'])
    if spec['vib']:
        c = vibrance(c, spec['vib'])
    return tuple(clamp01(v) for v in c)


def cube(spec):
    returns = []

    def fn(r, g, b):
        out = apply_look((r / (SIZE - 1), g / (SIZE - 1), b / (SIZE - 1)), spec)
        return tuple(min(65535, max(0, int(round(v * 65535)))) for v in out)

    return lut_wl3l.u16_table(SIZE, fn)


def generate(out_dir):
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    report = []
    for spec in LOOKS:
        blob = lut_wl3l.pack_wl3l(SIZE, payload=cube(spec))
        path = out_dir / f"{spec['slot']}.WL3L"
        path.write_bytes(blob)
        r, g, b = apply_look((0.18, 0.18, 0.18), spec)
        sr, sg, sb = apply_look((0.75, 0.58, 0.48), spec)
        report.append((spec, path, len(blob), (r, g, b), (sr, sg, sb)))
    print(f'{len(report)} looks -> {out_dir}')
    print('slot  name         bytes  18%gray(RGB 0-255)   skin(RGB 0-255)')
    for spec, path, n, gray, skin in report:
        print('%4d  %-10s %6d  %3d/%3d/%3d           %3d/%3d/%3d' % (
            spec['slot'], spec['key'], n,
            round(gray[0] * 255), round(gray[1] * 255), round(gray[2] * 255),
            round(skin[0] * 255), round(skin[1] * 255), round(skin[2] * 255)))
    return report


def list_looks():
    for spec in LOOKS:
        print('%d  %-6s %-6s %s' % (spec['slot'], spec['key'], spec['zh'], spec['note']))


def main(argv):
    ap = argparse.ArgumentParser(description='generate the nine in-camera LUT looks')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('gen')
    p.add_argument('--out-dir', default='presets/lut')
    sub.add_parser('list')
    args = ap.parse_args(argv)
    if args.cmd == 'list':
        list_looks()
    else:
        generate(args.out_dir)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
