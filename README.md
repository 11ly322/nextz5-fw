# NextZ5 — Nikon Z 5 / EXPEED 6 固件容器工具链

解密 · 解析 · 重打包 · 校验官方固件容器，并在此之上维护 **Z5 Extensions** 集成包（含卡上模块）。

本项目只做互操作性研究与格式记录：**不破解版权、不绕过硬件保险、不提供官方固件下载镜像**。你需要自备从尼康官网下载的官方升级包，以及一台你拥有的相机。

> 仓库当前发布版本：**v3.0.0**（B113 统一模块 p3k）。固件基线为官方 C 1.50；主线固件为 B108（内部 `01.50.01`），历史线为 1.9.x。主线与历史线的固件/模块不能混搭。

## ⚠️ 安全警告（先读）

1. **刷回原厂只用安装器生成的 `EG165050.BIN`（只含 MAIN）**，不要用尼康官网整包 `Z_5_0150.bin`。完整包会重写 EX、防抖、触摸等副处理器，中断可能造成不可软件恢复的损坏。
2. **刷机中不要关机、不要取电池或存储卡、不要按键。** 进度长时间不动时继续等待并记录屏幕，联系维护者；**不要拔电池**。
3. 只在**自有设备**上操作；第三方镜头兼容性有限（仅实测尼康、腾龙、唯卓仕；已有永诺 85 mm 异常案例）。
4. SAPP 救援**只能恢复 MAIN**；EX 损坏超出其能力，三键进不去就要送修。
5. 固件与卡模块必须成对使用；主线（B113）与历史线（1.9.x）不能混搭。

完整步骤与红线：[docs/02-flashing/RESTORE_STOCK.md](docs/02-flashing/RESTORE_STOCK.md) · [docs/02-flashing/FLASHING.md](docs/02-flashing/FLASHING.md) · [docs/02-flashing/SAPP_RESCUE.md](docs/02-flashing/SAPP_RESCUE.md)。

## 核心能力

| 能力 | 入口 | 说明 |
| --- | --- | --- |
| 容器解密 | `tools/decrypt.py` | 官方 `.bin` → 20 B 头部 + 明文 body（`.dec`） |
| 只读校验 | `tools/verify.py` | 目录、模块 CRC、包 CRC、尾部 14 字节零 |
| 模块构建 | `tools/mkmodule.py` | `.bi` 载荷 → 可刷写 `EG1650??.BIN`（版本/补丁/CRC） |
| 仅 MAIN 回滚 | `tools/mkrollback.py` | 官方 MAIN → 只含 MAIN 的裸模块（刷回原厂用） |
| 容器库 | `tools/z5fw.py` | CRC16、XOR 掩码、解析、校验、加解密、重打包 |
| LUT 工具 | `tools/lut_wl3l.py` / `tools/lut_presets.py` | WL3L 3D-LUT 容器与九个机内预设 |
| 胶片配方 | `tools/np3_gen.py` | NP3 写入器（侧载胶片配方） |
| 掩码数据 | `masks/z5_xor_tables.json` | T1/T2/T3（各 256 B），XOR 周期 16 MiB |

工具的依赖、参数、示例与输出见 **[docs/04-development/TOOLING.md](docs/04-development/TOOLING.md)**。

## 最小快速开始

要求：Python **3.10+**；自备官方 `Z_5_0150.bin`（36,011,790 B）。

```bash
# 解密：官方容器 → 头部 + 明文 body
python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec

# 校验：目录、模块 CRC、包 CRC
python tools/verify.py Z_5_0150.bin
```

注意：`crypt()` 是纯 Python 逐字节 XOR，36 MB 约需 50–60 秒，属于正常耗时。

## 当前发布

| 项目 | 值 |
| --- | --- |
| 最新发布 | **v3.0.0**（B113 统一模块 p3k，156,296 B / `8ce36dc9…`） |
| 主线固件 | B108（`2427efaa…`，内部 `01.50.01`，以 `EG165099.BIN` 分发） |
| 历史线 | 1.9.x（1.99 固件 `76162001…` + r55 模块 `b7833637…`） |
| 发布资产 | <https://github.com/11ly322/nextz5-fw/releases> |

v3.0.0 统一模块合并主线能力（LUT 成片 + 取景预览、柔光、磨皮、照片 i 菜单第 2 页）与本项目能力（NP3 自动导入、黄金/对角线辅助构图）。主线/历史线差异与回退见 [docs/03-features/MAINLINE.md](docs/03-features/MAINLINE.md)，全部版本见 [docs/05-releases/README.md](docs/05-releases/README.md)。

## 文档导航

| 文档 | 用途 | 读者 |
| --- | --- | --- |
| [docs/README.md](docs/README.md) | 文档中心：全部文档与阅读路径 | 所有人 |
| [docs/02-flashing/RESTORE_STOCK.md](docs/02-flashing/RESTORE_STOCK.md) | **刷回原厂必读**（安全权威） | 相机用户 |
| [docs/02-flashing/FLASHING.md](docs/02-flashing/FLASHING.md) | 裸模块刷写流程与失败判读 | 相机用户 |
| [docs/01-format/FORMAT.md](docs/01-format/FORMAT.md) | 容器/模块格式与 CRC | 开发者 |
| [docs/01-format/DIGEST.md](docs/01-format/DIGEST.md) | 头部摘要链、KDF、加载基址 | 开发者 |
| [docs/03-features/EXTENSIONS.md](docs/03-features/EXTENSIONS.md) | 集成包功能、安装、故障排查 | 相机用户 |
| [docs/03-features/MAINLINE.md](docs/03-features/MAINLINE.md) | 主线 B113 说明、限制与回退 | 相机用户 / 开发者 |
| [docs/03-features/LUT.md](docs/03-features/LUT.md) | 机内 3D LUT 与预设 | 相机用户 |
| [docs/03-features/SOFT_FOCUS.md](docs/03-features/SOFT_FOCUS.md) | 机内柔光 | 相机用户 |
| [docs/04-development/TOOLING.md](docs/04-development/TOOLING.md) | 12 个工具的统一说明 | 开发者 |
| [docs/04-development/CONTRIBUTING.md](docs/04-development/CONTRIBUTING.md) | 贡献边界、测试、发布流程 | 维护者 |
| [docs/05-releases/README.md](docs/05-releases/README.md) | 版本一览与各版说明 | 所有人 |

## 项目边界与许可

- 固件是 Nikon 的版权作品。本仓库**只包含自己写的代码、生成的预设/配方和从分析中得到的事实数据**，不包含固件本体、解密镜像、密钥或相机 dump。
- 本项目与尼康公司无关，未获授权或支持；修改/刷入固件可能导致设备损坏、数据丢失与保修失效，风险由操作者承担。
- 自写代码以 **MIT** 发布（[LICENSE](LICENSE)）；上游 WonderLantern 与 z5mod 为 MIT；字体为 Noto Sans / Noto Sans CJK SC（OFL 1.1，[licenses/OFL-Noto-CJK.txt](licenses/OFL-Noto-CJK.txt)）。
- 完整商标、风险与第三方声明见 [NOTICE.md](NOTICE.md)；第三方署名见 [docs/07-legal/ATTRIBUTION.md](docs/07-legal/ATTRIBUTION.md)。
