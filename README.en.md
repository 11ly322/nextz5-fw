# NextZ5 — Nikon Z 5 / EXPEED 6 firmware container toolkit

Decrypt, parse, repack and verify official firmware containers, plus the **Z5 Extensions** integration package (including the card module) built on top.

This is interoperability research and firmware-format documentation only: **no copyright circumvention, no hardware-fuse bypass, no mirroring of official firmware**. You need your own official update package from Nikon and a camera you own.

> Current release: **v3.0.0** (B113 unified module p3k). Firmware base is official C 1.50; the mainline firmware is B108 (internal `01.50.01`), the legacy line is 1.9.x. Mainline and legacy firmware/modules must not be mixed.

## ⚠️ Safety first

1. **Restore stock only with the installer-generated `EG165050.BIN` (MAIN only).** Never use Nikon's full package `Z_5_0150.bin`: it rewrites the EX sub-processor, stabilisation and touch controller, and an interruption can leave the camera unrecoverable by software.
2. **While flashing: do not power off, do not remove the battery or card, do not press buttons.** If the progress bar stalls, keep waiting, photograph the screen and contact the maintainer — **never pull the battery**.
3. Use **your own hardware** only; third-party lens compatibility is limited (tested with Nikon, Tamron and Viltrox only; one Yongnuo 85 mm case is known to fail).
4. The SAPP rescue **only restores MAIN**; a damaged EX is beyond it — if the three-button entry does not work, the camera needs service.
5. Firmware and card module must be used as a matched pair; mainline (B113) and legacy (1.9.x) must not be mixed.

Full checklist: [docs/02-flashing/RESTORE_STOCK.md](docs/02-flashing/RESTORE_STOCK.md) · [docs/02-flashing/FLASHING.md](docs/02-flashing/FLASHING.md) · [docs/02-flashing/SAPP_RESCUE.md](docs/02-flashing/SAPP_RESCUE.md).

## Capabilities

| Capability | Entry point | Notes |
| --- | --- | --- |
| Container decryption | `tools/decrypt.py` | official `.bin` → 20-byte header + plaintext body (`.dec`) |
| Read-only verification | `tools/verify.py` | directory, module CRCs, package CRC, trailing zeros |
| Module builder | `tools/mkmodule.py` | payload → flashable `EG1650??.BIN` (version, patches, CRC) |
| MAIN-only rollback | `tools/mkrollback.py` | official MAIN → bare MAIN module (restore stock) |
| Container library | `tools/z5fw.py` | CRC16, XOR mask, parse, verify, encrypt/decrypt, repack |
| LUT tools | `tools/lut_wl3l.py`, `tools/lut_presets.py` | WL3L container and the nine in-camera presets |
| Film recipes | `tools/np3_gen.py` | NP3 writer for side-loaded film profiles |
| XOR masks | `masks/z5_xor_tables.json` | T1/T2/T3 (256 B each), 16 MiB XOR period |

Dependencies, arguments, examples and outputs: **[docs/04-development/TOOLING.md](docs/04-development/TOOLING.md)**.

## Quick start

Requirements: Python **3.10+** and your own official `Z_5_0150.bin` (36,011,790 B).

```bash
python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec
python tools/verify.py Z_5_0150.bin
```

`crypt()` is a pure-Python byte-wise XOR: about 50–60 seconds for 36 MB is expected.

## Current release

| Item | Value |
| --- | --- |
| Latest release | **v3.0.0** (B113 unified module p3k, 156,296 B / `8ce36dc9…`) |
| Mainline firmware | B108 (`2427efaa…`, internal `01.50.01`, shipped as `EG165099.BIN`) |
| Legacy line | 1.9.x (1.99 firmware `76162001…` + r55 module `b7833637…`) |
| Release assets | <https://github.com/11ly322/nextz5-fw/releases> |

v3.0.0 merges mainline features (3D LUT stills + live-view preview, soft focus, skin softening, photo i-menu page 2) with project features (NP3 auto-import, golden-ratio/diagonal guides). See [docs/03-features/MAINLINE.md](docs/03-features/MAINLINE.md) and [docs/05-releases/README.md](docs/05-releases/README.md).

## Documentation

| Document | Purpose | Audience |
| --- | --- | --- |
| [docs/README.md](docs/README.md) | Documentation hub and reading paths | everyone |
| [docs/02-flashing/RESTORE_STOCK.md](docs/02-flashing/RESTORE_STOCK.md) | **Restoring stock — read first** | camera users |
| [docs/02-flashing/FLASHING.md](docs/02-flashing/FLASHING.md) | Bare-module flashing and failure diagnosis | camera users |
| [docs/01-format/FORMAT.md](docs/01-format/FORMAT.md) | Container/module format and CRC | developers |
| [docs/03-features/EXTENSIONS.md](docs/03-features/EXTENSIONS.md) | Extension package features and install | camera users |
| [docs/03-features/MAINLINE.md](docs/03-features/MAINLINE.md) | Mainline B113 notes, limits, rollback | users / developers |
| [docs/04-development/TOOLING.md](docs/04-development/TOOLING.md) | All twelve tools in one place | developers |
| [docs/04-development/CONTRIBUTING.md](docs/04-development/CONTRIBUTING.md) | Contribution boundaries and release flow | maintainers |
| [docs/05-releases/README.md](docs/05-releases/README.md) | Release index | everyone |

## Scope and licence

- Firmware is Nikon's copyrighted work. This repository contains only our own code, generated presets/recipes and factual data obtained from analysis — no firmware, decrypted images, keys or camera dumps.
- Not affiliated with or endorsed by Nikon. Modifying or flashing firmware can damage the camera, lose data and void the warranty; you operate at your own risk.
- Our code is **MIT** ([LICENSE](LICENSE)); WonderLantern and z5mod are MIT; Noto Sans / Noto Sans CJK SC is OFL 1.1 ([licenses/OFL-Noto-CJK.txt](licenses/OFL-Noto-CJK.txt)).
- Full notices: [NOTICE.md](NOTICE.md); attribution: [docs/07-legal/ATTRIBUTION.md](docs/07-legal/ATTRIBUTION.md).
