# NextZ5 — Nikon Z 5 / EXPEED 6 固件容器工具链

> 解密 · 解析 · 重打包 · 校验 ｜ decrypt · parse · repack · verify

对 Nikon Z 5 固件容器（`Z_5_0150.bin`，EXPEED 6 平台）的静态逆向记录，以及一套
可复现的**解密 / 重打包 / 校验 / 模块构建**工具。

本仓库**不包含**任何 Nikon 固件、解密后的镜像或修改后的可刷写文件。  
使用前请自备官方固件（你自己从尼康官网下载的那份）。

> 目的：互操作性研究与固件格式记录。请只在你自己拥有的设备上使用。

## 功能（v1.2 · Z5 Extensions 集成）

v1.2 起，Release 提供**完整可安装包**：固件 1.96 + 卡上模块，包含自定义快门音、
直方图/水平仪同框、网格样式、照片斑马纹、自定义 DISP、B 门定时、照片画幅（4:3/5:4/2.33:1）、
胶片颗粒、电量百分比、焦距显示、竖拍 UI、连拍提速等 20 项扩展。

完整清单、安装步骤、与上游的差异及署名见 **[docs/extensions.md](docs/extensions.md)**。

> 固件只做很小的钩子；功能代码在卡上的 `Z5APP.BIN`，删掉它即回原厂行为。

## 已验证的事实（真机）

- 容器格式完全解析：头部 20 字节摘要 + 32 字节明文标签 + 目录 + 模块 + 尾部 CRC。
- 容器与模块使用同一套 XOR 掩码（周期 16 MiB），跨机型/跨版本通用。
- 模块可以单独重打包：`payload + CRC16`，不需要外层容器摘要。
- 相机原生接受 SD 卡上的裸模块 `EG1650??.BIN`，写入并重启运行。
  版本号取自**文件名**中的两位（`??`），写入前会比较主/次版本。
- 用裸模块通道刷入改过代码的模块（`verify` 补丁）后，版本页显示新版本且新代码在运行
  ⇒ 机身侧的容器摘要校验被绕过。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| [tools/z5fw.py](tools/z5fw.py) | 容器库：CRC16、掩码、解析、校验、解密、重打包 |
| [tools/z5fw_cli.py](tools/z5fw_cli.py) | `decrypt` / `verify` 两个命令的共用实现 |
| [tools/decrypt.py](tools/decrypt.py) | 容器 → 解密镜像（.dec） |
| [tools/mkmodule.py](tools/mkmodule.py) | payload(.bi) → 可刷写模块（改版本、打补丁、追加 CRC） |
| [tools/verify.py](tools/verify.py) | 只读校验：目录、模块 CRC、尾部 CRC |
| [masks/z5_xor_tables.json](masks/z5_xor_tables.json) | 从固件恢复的 XOR 掩码表（T1/T2/T3，各 256 字节） |
| [docs/format.md](docs/format.md) | 容器与模块格式、CRC 约定 |
| [docs/digest.md](docs/digest.md) | 头部摘要链、EXPEED 6 KDF、加载基址 |
| [docs/patches.md](docs/patches.md) | 常用补丁位（verify、900s、时长上限、码率表） |
| [docs/flashing.md](docs/flashing.md) | 裸模块刷写流程与恢复 |
| [docs/extensions.md](docs/extensions.md) | Z5 Extensions 全功能集成、安装与署名 |

## 快速开始

```bash
# 1) 解密（需要自备官方固件）
python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec

# 2) 校验
python tools/verify.py Z_5_0150.bin

# 3) 构建一个只改版本号的模块（版本必须高于机身当前版本）
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.51.0 -o EG165051.BIN

# 4) 打补丁（示例：让容器摘要校验直接返回 0）
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.52.0 \
    --patch 1B6E10:00207047 -o EG165052.BIN
```

`payload` 是模块去掉末尾 2 字节 CRC 的内容；`--patch` 的偏移是**模块内偏移**
（不是文件偏移，也不是运行地址）。

## 关键结论（摘要）

- 模块加载基址 **0x10020000**（不是 0x10000000）。
- 头部摘要 = `SHA1(body[0x20:] || K8)`，`K8 = ROM[0x10000088..0x10000090] XOR keystream`；
  keystream 由模块名与状态字经 `k[i]=b+a*((i+1)*0x260+i(i+1)/2) mod 256` 生成，
  `a`、`b` 来自固件内的两张 256 字节表。K8 的 8 字节种子在 ROM 里，固件镜像内没有。
- 因此：**改过的容器无法重算头部摘要**；可行路径是裸模块（不走容器摘要）。
- 模块末尾有 4096 字节全零可执行空洞，可放 stub（用于 900s、钩子等），文件长度不变。

详见 `docs/`。

## 法律与风险

- 固件是 Nikon 的版权作品。本仓库只包含**自己写的代码**和**从分析中得到的事实数据**
  （掩码表），不含固件代码；请勿把官方固件或修改后的镜像提交到本仓库。
- 修改固件可能导致设备变砖、失去保修。刷写风险由操作者承担。
- 部分司法辖区对“规避技术措施”的工具/数据有额外限制，使用前请自行确认当地法律。

## License

本仓库中自写的代码以 MIT 发布（见 [LICENSE](LICENSE)）。Nikon 固件不在许可范围内，
相关声明见 [NOTICE.md](NOTICE.md)。
