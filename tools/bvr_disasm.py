"""Disassemble a range of the Z5 MAIN image (VA = 0x10020000 + file offset).

Verified: the "BVR1:%8d BVR2:%8d" string the research log places at VA
0x10195F50 sits at file offset 0x175F50, i.e. offset = VA - 0x10020000.

Usage: python bvr_disasm.py <main.bin> <start_va> <stop_va> [out.txt]
All addresses/values are hex; output is UTF-8 text.
"""
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

BASE = 0x10020000


def main() -> int:
    fw, start, stop = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16)
    out = sys.argv[4] if len(sys.argv) > 4 else None
    data = open(fw, 'rb').read()
    off = start - BASE
    code = data[off:off + (stop - start)]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = False
    lines = []
    for ins in md.disasm(code, start):
        # capstone ARM prints IT blocks with leading spaces already
        lines.append(f"0x{ins.address:08x}: {ins.mnemonic:<8} {ins.op_str}")
    text = "\n".join(lines) + "\n"
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"wrote {len(lines)} instructions to {out}")
    else:
        sys.stdout.reconfigure(encoding='utf-8')
        print(text)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
