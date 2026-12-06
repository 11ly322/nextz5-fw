# 工具说明（TOOLING）

本页集中说明 `tools/` 下的脚本。**事实部分**来自脚本源码与现有文档；末尾“改进建议”是建议，不是现状。

## 环境与通用约定

- Python **3.10+**；除 `bvr_disasm.py` 需要 `capstone` 外，其余脚本只用标准库；
- 除非特别说明，命令都在仓库根目录执行，脚本路径写 `tools/<name>.py`；
- 容器与模块的 XOR 掩码默认读取 `masks/z5_xor_tables.json`（可用 `-k/--key` 覆盖）；
- 本仓库不包含官方固件；`decrypt` / `verify` 需要你自备的官方 `Z_5_0150.bin`；
- 所有脚本都不接触相机，也不包含刷机逻辑（刷机见 `docs/02-flashing/`）。

## 工具总表

| 脚本 | 用途 | 参数形态 | 依赖 |
| --- | --- | --- | --- |
| `decrypt.py` | 官方容器 → 头部 + 明文 body | `image [-o out] [-k key]` | 标准库 |
| `verify.py` | 只读校验容器/明文 body | `image [-k key] [--plain]` | 标准库 |
| `mkmodule.py` | `.bi` 载荷 → 可刷写 `EG1650??.BIN` | `--payload --ver [--patch] -o` | 标准库 |
| `mkrollback.py` | 官方 MAIN → 只含 MAIN 的裸模块 | `--main --eg -o` | 标准库 |
| `z5fw.py` | 容器库（CRC16/XOR/解析/校验/加解密） | 库，无 CLI | 标准库 |
| `z5fw_cli.py` | `decrypt` / `verify` 的共用 CLI 实现 | 库，无 `__main__` | 标准库 |
| `lut_wl3l.py` | WL3L 3D-LUT 容器生成/检查 | 子命令 `identity` / `swap-rb` / `invert` / `from-cube` / `info` | 标准库 |
| `lut_presets.py` | 生成九个机内 LUT 预设 | 子命令 `gen` / `list` | 标准库 + `lut_wl3l` |
| `np3_gen.py` | 生成/查看 NP3 胶片配方 | `gen [outdir]` / `show <file>` | 标准库 |
| `bvr_disasm.py` | 反汇编 MAIN 指定地址区间 | `<main.bin> <start_va> <stop_va> [out.txt]` | `capstone` |
| `bvr_dump_parse.py` | 解析 B5 RAM dump 的 BVR 结构 | `<RAMD1.BIN> [--compare RAMD2.BIN]` | 标准库 |
| `bvr_struct_dump.py` | 打印 BVR 传输对象/请求结构 | `<RAMD.bin>` | 标准库 |
| `check_docs_links.py` | 检查仓库内相对链接（Markdown，可选 HTML） | `[--root] [--include-html] [--quiet]` | 标准库 |

## 逐项说明

### decrypt.py

- **用途**：把官方升级包解成 20 字节头部 + 明文 body（`.dec`）。
- **依赖**：`tools/z5fw.py`、默认掩码 `masks/z5_xor_tables.json`。
- **参数**：`image`；`-o/--out`（默认 `<image>.dec`）；`-k/--key`。
- **示例**：`python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec`
- **输出**：`.dec` 文件（头部 20 B + 明文 body）。
- **注意**：纯 Python 逐字节 XOR，36 MB 约 50–60 秒（见根 README FAQ 原文）。

### verify.py

- **用途**：只读校验目录、模块 CRC、包 CRC、尾部 14 字节零。
- **参数**：`image`；`-k/--key`；`--plain`（输入是 header20+明文 body）。
- **示例**：`python tools/verify.py Z_5_0150.bin`
- **输出**：文本结果；正常时打印 `RESULT: OK`（以脚本实际输出为准）。
- **注意**：不修改输入；耗时与 `decrypt` 同因（逐字节 XOR）。

### mkmodule.py

- **用途**：把模块载荷包成相机可接受的裸模块 `EG1650??.BIN`（写版本、打补丁、补 CRC）。
- **参数**：`--payload`（不含末尾 2 字节 CRC 的模块镜像）；`--ver`（如 `1.52.0`）；
  `--patch 偏移:十六进制字节`（可重复，偏移是**模块内偏移**）；`-o/--out`。
- **示例**：

```bash
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.51.0 -o EG165051.BIN
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.52.0 \
    --patch 1B6E10:00207047 -o EG165052.BIN
```

- **输出**：裸模块文件；文件名必须符合 `EG1650??.BIN`，否则相机不触发更新。
- **注意**：版本比较取文件名中的次版本两位；模块内 `Ver.` 只用于显示（详见 `docs/01-format/`）。

### mkrollback.py

- **用途**：把官方 MAIN 变成只含 MAIN 的裸模块（刷回原厂用）。
- **参数**：`--main`（已解码 MAIN，含自身 CRC）；`--eg`（同机型的已知可用
  `EG1650??.BIN`，作为尾部 trailer 模板）；`-o/--out`。
- **示例**：`python tools/mkrollback.py --main MAIN.BIN --eg EG165096.BIN -o EG165099.BIN`
- **注意**：恢复原厂只能用只含 MAIN 的文件；不要用尼康官网整包（见
  `docs/02-flashing/RESTORE_STOCK.md`）。

### z5fw.py（库）

公开入口（源码 `def`）：`crc16(data, crc=0)`、`load_key(path)`、`crypt(data, key)`、
`parse(body)`、`verify(body)`、`decrypt_file(path, keypath)`、`encrypt_body(body, key)`、
`read_header(path)`。

- `crc16`：CCITT poly `0x1021`、init 0（具体参数以源码为准）；
- `crypt`：对称 XOR，`data` 必须从文件偏移 `0x20` 开始；
- `parse`/`verify`：作用于明文 body；
- 无命令行入口，供 `decrypt.py` / `verify.py` 与其它脚本导入。

### z5fw_cli.py（共用实现）

- 提供 `main(command, argv)`，由 `decrypt.py`、`verify.py` 调用；
- **没有** `if __name__ == '__main__'`，直接运行该文件不会产生 CLI 行为；
- 参数定义（image、`-o`、`-k`、`--plain`）以本文件为准。

### lut_wl3l.py

- **用途**：生成/检查 WL3L 3D-LUT 容器；不接触相机，不实现相机侧解析。
- **子命令**：
  - `identity` / `swap-rb` / `invert`：`--size`（默认 17）、`-o/--out`；
  - `from-cube`：`--cube`、`--size`（重采样目标；相机用 17，也支持 9/5/3/2）、`-o/--out`；
  - `info <file>`：打印 magic/版本/尺寸/域/载荷大小。
- **示例**：`python tools/lut_wl3l.py from-cube --cube look.cube --size 17 -o 1.WL3L`
- **注意**：文件头为 22 B（`WL3L`、version=1、size、domain、reserved），其余为
  `size³ × 3 × u16`，红通道最快；详见脚本头部注释与 `docs/03-features/LUT.md`。

> **扩展 `.WL3`**：Release 的 LUT 文件在裸 WL3L 后追加 `Z5NM` 名称与 `Z5TH` PNG 缩略图，
> 约 31 KB。`info` 只接受裸 WL3L；对发布文件报长度不符是工具限制，不是文件损坏。

### lut_presets.py

- **用途**：生成九个实用的机内 LUT 预设。
- **子命令**：`gen --out-dir`（默认 `presets/lut`）；`list`。
- **示例**：`python tools/lut_presets.py gen --out-dir presets/lut`
- **输出**：`1.WL3L … 9.WL3L`（以及脚本实际产生的其它文件，以运行为准）。

### np3_gen.py

- **用途**：生成经典尼康优化校准 `.NP3` 文件；也可解析查看。
- **子命令**：`gen [outdir]`（写 `FC01..FC04` + `list.txt`）；`show <file.NP3>`。
- **示例**：`python tools/np3_gen.py gen presets/np3`
- **注意**：脚本内默认输出目录写死为本机路径；**调用时请显式传 `outdir`**。配方清单与
  用法见 `presets/np3/README.md`。

### bvr_disasm.py

- **用途**：按运行地址反汇编 MAIN 镜像的一段（VA = `0x10020000` + 文件偏移）。
- **依赖**：`capstone`（本仓库未固定版本）；地址/长度参数均为十六进制。
- **示例**：`python tools/bvr_disasm.py MAIN.bin 0x1009F33A 0x1009F360 out.txt`
- **输出**：UTF-8 文本反汇编（可写文件）。

### bvr_dump_parse.py / bvr_struct_dump.py

- **用途**：解析 B5 RAM dump（`RAMD*.BIN`）中的 BVR 传输对象与请求结构。
- **参数**：前者 `RAMD1.BIN [--compare RAMD2.BIN]`；后者 `RAMD.bin`。
- **前提**：dump 需为脚本预期的 `B5RD`/B5 格式；超出格式会报错退出。
- **注意**：属于研究工具，依赖固定地址假设，换固件/机型后结论可能失效（详见
  `docs/06-research/BVR_PROTOCOL.md`）。

## 改进建议（不是现状）

### check_docs_links.py

- **用途**：检查仓库内相对链接是否指向存在的文件；不检查外部 URL、页内锚点。
- **参数**：`--root`（默认仓库根）；`--include-html` 同时检查 HTML 的 `href/src`；
  `--quiet` 只输出失败。
- **示例**：`python tools/check_docs_links.py`、`python tools/check_docs_links.py --include-html`
- **输出**：检查数量；失败时逐条打印 `文件:行: 目标` 并以退出码 1 结束。
- **注意**：旧路径跳转 stub 存在时，指向旧路径的链接也会被视为有效。

## 改进建议（不是现状）

- 为 `decrypt.py`、`verify.py`、`np3_gen.py`、`bvr_*.py` 统一加 `argparse` 与 `--help`；
- 给 `z5fw_cli.py` 增加 `__main__`，让它可以独立运行；
- 把 `np3_gen.py` 的默认输出目录改成相对仓库的路径（当前为本机绝对路径）；
- 统一 `-o/--out`、`-k/--key` 的命名与退出码约定；
- 如需长期维护，可增加 `tests/` 与真实固件的只读回归（需要自备官方包）。

> 以上建议不改变现有行为；本次文档重组没有修改任何脚本逻辑。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
