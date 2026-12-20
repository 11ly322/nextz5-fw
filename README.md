# NextZ5 — Nikon Z 5 / EXPEED 6 固件容器工具链

[![Version](https://img.shields.io/badge/version-v4.1.0-1a5276?style=flat-square)](https://github.com/11ly322/nextz5-fw/releases)
[![Firmware](https://img.shields.io/badge/firmware-C125%20%2F%20C140-1a5276?style=flat-square)](docs/03-features/MAINLINE.md)
[![Risk](https://img.shields.io/badge/risk-high%20%C2%B7%20read%20first-c0392b?style=flat-square)](docs/02-flashing/RESTORE_STOCK.md)
[![Python](https://img.shields.io/badge/python-3.10%2B-27ae60?style=flat-square)](docs/04-development/TOOLING.md)
[![License](https://img.shields.io/badge/license-MIT-27ae60?style=flat-square)](LICENSE)

解密 · 解析 · 重打包 · 校验官方固件容器，并在此之上维护 **Z5 Extensions** 集成包（含卡上模块）。

> [!CAUTION]
> **刷机有风险，请先读完再动手。**
>
> - **刷回原厂只用安装器生成的 `EG165050.BIN`（只含 MAIN）**，![stock restore: EG165050 only](https://img.shields.io/badge/stock%20restore-EG165050%20only-c0392b?style=flat-square) 不要用尼康官网整包 `Z_5_0150.bin`。完整包会重写 EX、防抖、触摸等副处理器，中断可能造成不可软件恢复的损坏。
> - ![flashing: do not power off or remove battery](https://img.shields.io/badge/flashing-do%20not%20remove%20battery-c0392b?style=flat-square) 刷机中不要关机、不要取电池或存储卡、不要按键。进度长时间不动时继续等待并记录屏幕；**不要拔电池**。
> - 只在**自有设备**上操作；第三方镜头兼容性有限（仅实测尼康、腾龙、唯卓仕；已有永诺 85 mm 异常案例）。
> - SAPP 救援**只能恢复 MAIN**；EX 损坏超出其能力，三键进不去就要送修。
> - 固件与卡模块必须成对使用；主线（C140）与旧主线/历史线（B113、1.9.x）不能混搭。**v4.1.0 为预发布（未实机验证）**。
>
> 完整步骤与红线：[刷回原厂必读](docs/02-flashing/RESTORE_STOCK.md) · [裸模块刷写](docs/02-flashing/FLASHING.md) · [SAPP 救援](docs/02-flashing/SAPP_RESCUE.md)。

老玩家带路：这仓库不是“一键刷机包”，而是**工具链 + 可复现的发布资产 + 踩坑记录**。第一次来，先看下面的 30 秒分流，再进对应文档；想先跑工具，直接跳到 [最小快速开始](#最小快速开始)。

## 30 秒选路

| 你是 | 先读 | 为什么 |
| --- | --- | --- |
| 相机用户，想装/升级/用功能 | [RESTORE_STOCK](docs/02-flashing/RESTORE_STOCK.md) → [FLASHING](docs/02-flashing/FLASHING.md) → [EXTENSIONS](docs/03-features/EXTENSIONS.md) | 先知道怎么回原厂，再装；功能入口在集成包文档 |
| 开发者，想解析/重打包/校验 | [FORMAT](docs/01-format/FORMAT.md) → [DIGEST](docs/01-format/DIGEST.md) → [TOOLING](docs/04-development/TOOLING.md) | 先弄清容器与校验，再用工具 |
| 已经黑屏，要救砖 | [SAPP_RESCUE](docs/02-flashing/SAPP_RESCUE.md) → [RESTORE_STOCK](docs/02-flashing/RESTORE_STOCK.md) | 先判断能否救、再恢复；EX 损坏需送修 |

## 核心能力

| 能力 | 入口 | 一句话说明 |
| --- | --- | --- |
| 容器解密 | [`tools/decrypt.py`](tools/decrypt.py) | 官方 `.bin` → 20 B 头部 + 明文 body（`.dec`） |
| 只读校验 | [`tools/verify.py`](tools/verify.py) | 目录、模块 CRC、包 CRC、尾部 14 字节零，一次查完 |
| 模块构建 | [`tools/mkmodule.py`](tools/mkmodule.py) | `.bi` 载荷 → 可刷写 `EG1650??.BIN`（版本/补丁/CRC） |
| 仅 MAIN 回滚 | [`tools/mkrollback.py`](tools/mkrollback.py) | 官方 MAIN → 只含 MAIN 的裸模块，刷回原厂用 |
| 容器库 | [`tools/z5fw.py`](tools/z5fw.py) | CRC16、XOR 掩码、解析、校验、加解密、重打包 |
| LUT 工具 | [`tools/lut_wl3l.py`](tools/lut_wl3l.py) / [`tools/lut_presets.py`](tools/lut_presets.py) | WL3L 3D-LUT 容器与十个机内预设 |
| 胶片配方 | [`tools/np3_gen.py`](tools/np3_gen.py) | NP3 写入器（侧载胶片配方） |
| 文档自检 | [`tools/check_docs_links.py`](tools/check_docs_links.py) | 检查 README/docs/site 的相对链接，防死链 |
| 掩码数据 | [`masks/z5_xor_tables.json`](masks/z5_xor_tables.json) | T1/T2/T3（各 256 B），XOR 周期 16 MiB |

工具的依赖、参数、示例与输出见 **[TOOLING.md](docs/04-development/TOOLING.md)**。

## 最小快速开始

要求：Python **3.10+**；自备官方 `Z_5_0150.bin`（36,011,790 B）。

```bash
# 解密：官方容器 → 头部 + 明文 body
python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec

# 校验：目录、模块 CRC、包 CRC
python tools/verify.py Z_5_0150.bin
```

> [!TIP]
> 别慌，它不是在卡死：`crypt()` 是纯 Python 逐字节 XOR，36 MB 约需 **50–60 秒**，属于正常耗时。校验通过会打印 `RESULT: OK`。

## 当前发布

| 项目 | 值 |
| --- | --- |
| 最新发布 | **v4.1.0 预发布**（C140 + NP3 自动导入 + 黄金/对角线构图，269,144 B / `9e53eba2…`；**未实机验证**） |
| 稳定版 | **v4.0.0**（上游 C140，276,884 B / `5b48b7f9…`） |
| 主线固件 | C125（`a425a4f3…`，以 `EG165099.BIN` 分发；从 B113/B108 升级必须刷） |
| 旧主线 | v3.0.0（B108 `2427efaa…` + p3k `8ce36dc9…`，含 NP3 自动导入/黄金构图） |
| 历史线 | 1.9.x（1.99 固件 `76162001…` + r55 模块 `b7833637…`） |
| 发布资产 | <https://github.com/11ly322/nextz5-fw/releases> |

v4.0.0 同步上游 C140：实况照片、像素位移（4/8/16/24 张 + PC 合成）、L84 LUT 新引擎（16 槽）、柔焦取景预览、宽区人脸实际对焦、B82 连拍定格/提速（需 C125 固件门控）。**v4.1.0 预发布**在 C140 上移植恢复本项目的 NP3 自动导入与黄金/对角线构图（源码补丁可复现），但**尚未实机验证**；稳定使用仍建议 v4.0.0。需要 v3.0.0 的 B113 能力请留在 v3.0.0。差异、升级与回退见 [MAINLINE.md](docs/03-features/MAINLINE.md)、[v4.1.0 预发布说明](docs/05-releases/RELEASE-4.1.0.md)、[C140 移植文档](docs/04-development/C140_PORT.md)，全部版本见 [发布记录](docs/05-releases/README.md)。

## 文档导航

| 文档 | 用途 | 读者 |
| --- | --- | --- |
| [docs/README.md](docs/README.md) | 文档中心：全部文档与阅读路径 | 所有人 |
| [刷回原厂必读](docs/02-flashing/RESTORE_STOCK.md) | **安全权威**：只刷只含 MAIN 的 `EG165050.BIN` | 相机用户 |
| [裸模块刷写](docs/02-flashing/FLASHING.md) | 文件名、放置、版本比较、失败判读 | 相机用户 |
| [SAPP 救援](docs/02-flashing/SAPP_RESCUE.md) | 黑屏救援边界与实测记录 | 相机用户 |
| [容器格式](docs/01-format/FORMAT.md) | 容器/模块/CRC 与重打包 | 开发者 |
| [摘要与 KDF](docs/01-format/DIGEST.md) | 头部摘要链、EXPEED 6 KDF | 开发者 |
| [集成包功能](docs/03-features/EXTENSIONS.md) | 功能、安装、故障排查 | 相机用户 |
| [主线说明](docs/03-features/MAINLINE.md) | C140 基线、来源、自有功能边界与回退 | 相机用户 / 开发者 |
| [机内 LUT](docs/03-features/LUT.md) | WL3L/旧线 LUT 说明（C140 改用 L84，见发布说明） | 相机用户 |
| [机内柔光](docs/03-features/SOFT_FOCUS.md) | 白柔/黑柔算法与已知问题 | 相机用户 |
| [工具说明](docs/04-development/TOOLING.md) | 12 个工具的用途/参数/示例 | 开发者 |
| [贡献指南](docs/04-development/CONTRIBUTING.md) | 边界、测试、发布流程 | 维护者 |
| [v4.0.0 发布说明](docs/05-releases/RELEASE-4.0.0.md) | C140 资产、安装、回退 | 相机用户 |
| [v4.1.0 预发布说明](docs/05-releases/RELEASE-4.1.0.md) | C140 移植 NP3/构图（未实机） | 相机用户 |
| [C140 移植文档](docs/04-development/C140_PORT.md) | 补丁、槽/ID/位分配、复现构建 | 开发者 |
| [发布记录](docs/05-releases/README.md) | 版本一览与各版说明 | 所有人 |

## 项目边界与许可

- 固件是 Nikon 的版权作品。本仓库**只包含自己写的代码、生成的预设/配方和从分析中得到的事实数据**，不包含固件本体、解密镜像、密钥或相机 dump。
- 本项目与尼康公司无关，未获授权或支持；修改/刷入固件可能导致设备损坏、数据丢失与保修失效，风险由操作者承担。
- 自写代码以 **MIT** 发布（[LICENSE](LICENSE)）；上游 WonderLantern 与 z5mod 为 MIT；字体为 Noto Sans / Noto Sans CJK SC（OFL 1.1，[licenses/OFL-Noto-CJK.txt](licenses/OFL-Noto-CJK.txt)）。
- 完整商标、风险与第三方声明见 [NOTICE.md](NOTICE.md)；第三方署名见 [ATTRIBUTION.md](docs/07-legal/ATTRIBUTION.md)。
