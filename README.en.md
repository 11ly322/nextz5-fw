# NextZ5 — Nikon Z 5 / EXPEED 6 firmware container toolkit

> decrypt · parse · repack · verify

NextZ5 is an open research toolkit for the **Nikon Z 5 (EXPEED 6)** firmware container
(`Z_5_0150.bin`). It splits the official update package into modules, verifies every layer
of checksums, repacks modified modules into the bare `EG1650??.BIN` form the camera
accepts, and ships the **Z5 Extensions** integration package on top of that.

- **Not** about breaking copyright, bypassing hardware fuses or mirroring official firmware.
- **You need** your own copy of the official update from Nikon and a camera you own.

> Interoperability research and firmware-format documentation only. Modifying firmware is
> risky; use your own hardware.

> **Restoring stock: use only the `EG165050.BIN` that the installer writes into the
> “刷回原厂用这个（只含原厂MAIN）” folder. Never use Nikon's full package `Z_5_0150.bin`.**
> The full package also rewrites sub-processors (EX), stabilisation and the touch controller
> inside progress block 1; pulling the battery there can brick the camera beyond software
> recovery. Details: [docs/RESTORE_STOCK.md](docs/RESTORE_STOCK.md).

## Features

| Capability | Entry point | Notes |
| --- | --- | --- |
| Container decryption | `tools/decrypt.py` | official `.bin` → header + plaintext body |
| Read-only verification | `tools/verify.py` | directory, module CRCs, package CRC, trailing zeros |
| Module builder | `tools/mkmodule.py` | payload → flashable `EG1650??.BIN` (version, patches, CRC) |
| Container library | `tools/z5fw.py` | CRC16, XOR mask, parse, verify, encrypt/decrypt, repack |
| XOR masks | `masks/z5_xor_tables.json` | T1/T2/T3 (256 B each), restored from firmware |
| 3D LUT tools | `tools/lut_wl3l.py`, `tools/lut_presets.py` | WL3L container and the nine in-camera presets |
| Film recipes | `tools/np3_gen.py` | NP3 writer for the side-loaded film profiles |

Starting with v1.2 every release ships a complete installable package: integrated firmware
1.99 plus the card module `Z5APP.BIN`. The firmware keeps only small hooks; all features run
from the card module, so deleting `Z5APP.BIN` returns the camera to stock behaviour.
See [docs/EXTENSIONS.md](docs/EXTENSIONS.md).

## Usage

```bash
# decrypt: official container -> header + plaintext body
python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec

# verify: directory, module CRCs, package CRC
python tools/verify.py Z_5_0150.bin

# rebuild a module with a new version (the ?? in the name is what the camera compares)
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.51.0 -o EG165051.BIN

# patch before packing (offsets are module offsets, not file or runtime addresses)
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.52.0 \
    --patch 1B6E10:00207047 -o EG165052.BIN

# wrap an official MAIN back into a bare rollback module
python tools/mkrollback.py --main MAIN.BIN --eg EG165096.BIN -o EG165099.BIN
```

Installing the extensions: copy `Z5APP.BIN` to the card root, keep `SHUTTER/MENU.DAT`,
the shutter sounds and `Z5LOG` placeholders, and power-cycle. Restoring stock is described
in [docs/RESTORE_STOCK.md](docs/RESTORE_STOCK.md).

## Repository layout

| Path | Contents |
| --- | --- |
| `tools/` | Python CLIs (standard library only) |
| `masks/` | XOR mask tables restored from firmware |
| `presets/lut/` | nine in-camera LUT presets (`1.WL3L … 9.WL3L`) |
| `docs/` | documentation, index in [docs/README.md](docs/README.md) |
| `docs/releases/` | per-version release notes |
| `index.html` | GitHub Pages landing page |
| `licenses/` | third-party licence texts |

## Documentation

Start at [docs/README.md](docs/README.md): format, digest/KDF, patches, flashing, restore
to stock, SAPP rescue, extensions, LUT, soft focus, attribution.

## Version and compatibility

| Item | Value |
| --- | --- |
| Target body | Nikon Z 5 |
| Firmware base | C 1.50 (`Z_5_0150.bin`) |
| Integrated firmware | 1.99 (since v1.3) |
| Latest release | v1.9.2 (soft focus) |
| Card module | `Z5APP.BIN`, r55, 127,984 B, `b7833637…` |
| Verified bodies | Z 5 (hardware); mask tables cross-checked on other EXPEED 6 bodies |

## Development

```bash
python -m py_compile tools/*.py
python tools/verify.py <official Z_5_0150.bin>     # RESULT: OK
python tools/decrypt.py <official Z_5_0150.bin> -o a.dec
```

Never commit firmware, decrypted images, keys or dumps; `.gitignore` covers the usual
suffixes. See [AGENTS.md](AGENTS.md) for the full repository rules.

## Licence and credits

Own code is **MIT** ([LICENSE](LICENSE)). Extensions and the card module come from
**Wonder Lantern Z5 Extensions** (MIT); the loader/SDK from **z5mod** (MIT); fonts from
**Noto Sans / Noto Sans CJK SC** (OFL 1.1, [licenses/OFL-Noto-CJK.txt](licenses/OFL-Noto-CJK.txt)).
See [NOTICE.md](NOTICE.md) and [docs/ATTRIBUTION.md](docs/ATTRIBUTION.md).

This project is not affiliated with Nikon.
