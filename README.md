# NextZ5 — Nikon Z 5 / EXPEED 6 固件容器工具链

> 解密 · 解析 · 重打包 · 校验 ｜ decrypt · parse · repack · verify

NextZ5 是一套面向 **Nikon Z 5（EXPEED 6 平台）** 固件容器（`Z_5_0150.bin`）的开源研究工具：
把官方升级包拆成模块、验证每一层校验、按需重打包成相机能接受的裸模块，并在此之上提供
**Z5 Extensions 全功能集成包**（v1.2 起）。

- **不做**：破解版权、绕过硬件保险、提供官方固件下载镜像。
- **需要**：你自己从尼康官网下载的官方固件；以及一台你拥有的相机。

> 目的：互操作性研究与固件格式记录。修改固件有风险，请只在自有设备上使用。

> ### ⚠️ 刷回原厂必读（2026-12-05 更新）
>
> 请用安装器生成的「刷回原厂用这个（只含原厂MAIN）」文件夹里的 `EG165050.BIN` 恢复原厂。
> **不要用尼康官网的完整包 `Z_5_0150.bin`。**
>
> - **为什么**：本项目只改 MAIN。原厂 MAIN 单文件只重写 MAIN，副处理器 EX 等其他部分都不动。
>   作者已实机测试：用它刷回原厂，再刷回扩展固件，都正常。
> - **用完整包会怎样**：完整包除了 MAIN，还会重写副处理器 EX、机身防抖 VR、触摸屏。这几部分都在
>   进度条的**第 1 格**里完成，可能停很久。如果这时取出电池，相机可能完全无法开机，并且不能用
>   软件修复，只能拆机或送尼康维修。
> - **已经发生过**：一位用户用完整包刷回原厂，在第 1 格停约 20 分钟后取出电池，相机无法使用。
> - **刷机前**：电池充满；取下第三方镜头，装尼康镜头或机身盖；卡上只放一个固件文件。
> - **刷机中**：不要关机、不要取出电池或存储卡、不要按键。进度长时间不动时继续等待，拍下屏幕并
>   联系维护者，**不要取出电池**。
> - **镜头兼容性**：只测试过尼康原厂、腾龙、唯卓仕。其他第三方镜头（特别是其他国产品牌）不能保证
>   正常使用。已有一例：永诺 85 mm 无法识别光圈环、无法激活镜头，原因调查中。
> - **救砖的范围**：SAPP 救援**只能救 MAIN**。EX 损坏时它也无能为力。
>
> 完整步骤见 [docs/RESTORE_STOCK.md](docs/RESTORE_STOCK.md)。

---

## 功能

### 工具链（本仓库主体）

| 能力 | 入口 | 说明 |
| --- | --- | --- |
| 容器解密 | `tools/decrypt.py` | 官方 `.bin` → 头部 + 明文 body（`.dec`） |
| 只读校验 | `tools/verify.py` | 目录、模块 CRC、包 CRC、尾部 14 字节零 |
| 模块构建 | `tools/mkmodule.py` | `.bi` 载荷 → 可刷写 `EG1650??.BIN`（改版本、打补丁、补 CRC） |
| 模块回滚 | `tools/mkrollback.py` | 官方 MAIN → 只含 MAIN 的裸模块（刷回原厂用） |
| 容器库 | `tools/z5fw.py` | CRC16、XOR 掩码、解析、校验、加解密、重打包 |
| 共用 CLI | `tools/z5fw_cli.py` | `decrypt` / `verify` 两个子命令的实现 |
| LUT 工具 | `tools/lut_wl3l.py` / `tools/lut_presets.py` | WL3L 容器与九个机内预设的生成器 |
| 胶片配方 | `tools/np3_gen.py` | NP3 写入器（侧载胶片配方） |
| 掩码数据 | `masks/z5_xor_tables.json` | 从固件恢复的 T1/T2/T3（各 256 B），跨机型通用 |

### Z5 Extensions 集成包（Release）

v1.2 起，Release 提供**完整可安装包**：集成固件 + 卡上模块 `Z5APP.BIN`。功能清单：

自定义快门声音 · 中英文菜单 · 直方图与水平仪同框 · 取景网格 3×3/2×2 ·
照片高光显示（斑马纹） · 待机唤醒修复 · 竖拍显示与触控（测试） · 焦距显示 ·
电量百分比 · 扩展功能分组菜单（竖拍/显示/胶片） · 自定义 DISP（DISP0–3） · B 门定时 ·
照片画幅 4:3/5:4/2.33:1 · 胶片颗粒 FUJI400/HP5（含 NEF XMP） · 电脑读取照片加速 ·
测试记录 · 双卡/慢卡开机加载 · 胶片日期水印（5 格式/4 色/光晕） · USB 直连 PTP（实验） ·
连拍提速（测试，仅 AF-S） · **机内 3D LUT（实验，九预设，快速/标准可切）** ·
**机内柔光（白柔/黑柔 × 三档，v1.9.2）**

逐项说明、菜单路径与已知问题见 **[docs/EXTENSIONS.md](docs/EXTENSIONS.md)**、
**[docs/LUT.md](docs/LUT.md)**、**[docs/SOFT_FOCUS.md](docs/SOFT_FOCUS.md)**。

> 架构要点：固件只保留很小的钩子；功能代码在卡上的 `Z5APP.BIN`。
> 删掉 `Z5APP.BIN` 相机即回到原厂行为（钩子仍在但不生效）。

### 主线：WonderLantern B113（v2.0.0 起）

本项目以 **WonderLantern/wonder-lantern-z5** 为主线。v2.1.0 起把上游 `main` 的完整
源码快照合并进仓库 `upstream/wonder-lantern-z5/`（commit `0aef90d`，MIT）；发布资产为
B108 固件（`EG165099.BIN`，内部 `Ver.01.50.01`，本机重建 `2427efaa…`）与 B113 卡模块。
v3.0.0 起统一模块 p3k（156,296 B，`8ce36dc9…`）合并主线与本项目能力；v2.x 主线模块为
174,244 B（`decac246…`，上游 MIT 二进制）。功能：宽区域 AF（L/S）主体识别、机内
3D LUT 实时取景预览、机内柔焦（白柔/黑柔）、人像美颜磨皮、照片 i 菜单第 2 页与
`f1` 42 行、固件内置汉字字库、视频码率、连拍定格等。

1.9.x（1.99 固件 + r55 模块）是历史线，保留发布资产与 `LUT设置` / `柔光设置`。
v3.0.0 起主线统一模块在 `FILM → Color` 时自动导入 NP3 配方（C-1…C-4）；Release 与
仓库 `presets/np3/` 也提供同一批 `FC01–FC04.NP3`，可继续用原厂
「管理优化校准 → 载入/保存 → 从卡载入」载入。主线与历史线的固件/模块不能混搭。
来源、可复现性、限制与回退见 **[docs/MAINLINE.md](docs/MAINLINE.md)**。

---

## 环境

| 项目 | 要求 |
| --- | --- |
| Python | 3.10+（只用标准库） |
| 输入 | 官方 `Z_5_0150.bin`（36,011,790 B，SHA-256 `efc0ce70…7ee776`） |
| 系统 | Windows / Linux / macOS 均可；本仓库在 Windows 上开发验证 |

---

## 使用

### 1. 解密与校验

```bash
# 解密：官方容器 → 头部 + 明文 body
python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec

# 校验：目录、模块 CRC、包 CRC
python tools/verify.py Z_5_0150.bin
```

### 2. 生成可刷写模块

```bash
# 只改版本号
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.51.0 -o EG165051.BIN

# 打补丁（示例：verify 恒返回 0）
python tools/mkmodule.py --payload eg1650_015001.bi --ver 1.52.0 \
    --patch 1B6E10:00207047 -o EG165052.BIN

# 官方 MAIN → 只含 MAIN 的裸模块（刷回原厂用）
python tools/mkrollback.py --main MAIN.BIN --eg EG165096.BIN -o EG165099.BIN
```

- `payload` 是模块**去掉末尾 2 字节 CRC** 的内容；
- `--patch` 的偏移是**模块内偏移**，不是文件偏移，也不是运行地址；
- 输出文件名必须遵循 `EG1650??.BIN`（`??` = 目标次版本两位），否则相机不会触发更新。

### 3. 安装扩展

1. 卡根只放集成固件 `EG165099.BIN` → 设定菜单 → 固件版本 → 更新（完成后关机取电池片刻）；
2. 把 Release 里的 `Z5APP.BIN`、`SHUTTER\`、`Z5LOG\` 复制到卡根；
3. 卡上建 `A:\LUT\`，放入 `1.WL3 … 10.WL3`（不使用 LUT 可跳过）；
4. 开机后设定菜单最后出现 `LUT设置` / `柔光设置` 即生效。

> **v2.0.0+（主线）**：`EG165099.BIN` 的内容是上游 B108 固件（内部 `01.50.01`），
> 更新页显示 `当前 → 1.50`、刷完版本页显示 `C 1.50` 都属正常；模块需用本包的
> `Z5APP.BIN`（v3.0.0 p3k，156,296 B）。回历史线 1.9.x 时再刷 v1.9.2 的 `EG165099.BIN`。

完整步骤见 Release 里的 `README.md`；刷写细节见 [docs/FLASHING.md](docs/FLASHING.md)。

### 4. 刷回原厂（重点）

**只刷**安装器生成的 `EG165050.BIN`，不要用官网整包。完整清单（电量、镜头、卡上文件、
刷机中的红线、进度停住怎么办）见 **[docs/RESTORE_STOCK.md](docs/RESTORE_STOCK.md)**。

### 5. 出问题怎么办

| 现象 | 先看 |
| --- | --- |
| 更新页报文件无效 / 更新失败 | [docs/FLASHING.md](docs/FLASHING.md) 第 6 节 |
| 黑屏、无菜单、USB 不识别 | [docs/SAPP_RESCUE.md](docs/SAPP_RESCUE.md)（三键进不去就要送修） |
| 扩展功能不出现 | 确认卡根有 `Z5APP.BIN`、固件是集成版；删掉它即回原厂行为 |

---

## 仓库内容

| 路径 | 内容 |
| --- | --- |
| [tools/](tools/) | Python CLI（仅标准库）与 Windows 打包工具 |
| [masks/](masks/) | 从固件恢复的 XOR 掩码表 |
| [presets/lut/](presets/lut/) | 九个机内 LUT 预设（`1.WL3L … 9.WL3L`） |
| [presets/np3/](presets/np3/) | 四份 NP3 胶片配方（`FC01.NP3 … FC04.NP3`，主线上用原厂「从卡载入」） |
| [upstream/](upstream/) | 上游主线源码快照 `upstream/wonder-lantern-z5/`（`0aef90d`，MIT，只读基线） |
| [docs/](docs/) | 文档，索引见 [docs/README.md](docs/README.md) |
| [docs/releases/](docs/releases/) | 各版本发布说明 |
| [index.html](index.html) | GitHub Pages 落地页 |
| [licenses/](licenses/) | 第三方许可证原文（Noto CJK OFL） |
| [AGENTS.md](AGENTS.md) / [PLAN.md](PLAN.md) | 仓库约定 / 计划与已知问题 |
| [NOTICE.md](NOTICE.md) / [LICENSE](LICENSE) | 版权、商标与第三方声明 / MIT |

---

## 文档

完整索引：**[docs/README.md](docs/README.md)**

- 格式与原理：[FORMAT](docs/FORMAT.md) · [DIGEST](docs/DIGEST.md) · [PATCHES](docs/PATCHES.md)
- 刷机与恢复：**[RESTORE_STOCK](docs/RESTORE_STOCK.md)** · [FLASHING](docs/FLASHING.md) · [SAPP_RESCUE](docs/SAPP_RESCUE.md)
- 功能说明：[EXTENSIONS](docs/EXTENSIONS.md) · [LUT](docs/LUT.md) · [导入自定义 LUT](docs/IMPORT_LUT.md) · [SOFT_FOCUS](docs/SOFT_FOCUS.md) · [主线说明](docs/MAINLINE.md)
- 发布记录：[docs/releases/](docs/releases/) · 署名：[ATTRIBUTION](docs/ATTRIBUTION.md)

---

## 版本与兼容性

| 项目 | 值 |
| --- | --- |
| 目标机型 | Nikon Z 5 |
| 固件基础 | C 1.50（`Z_5_0150.bin`） |
| 主线源码 | `upstream/wonder-lantern-z5/`（上游 `main`，`0aef90d`，MIT） |
| 主线固件 | **B108**（`2427efaa…`，v2.0.0 起；内部 `01.50.01`，以 `EG165099.BIN` 分发） |
| 历史线固件 | **1.99**（`76162001…`，v1.3–v1.9.2） |
| 最新发布 | **v3.0.0**（B113 统一模块 p3k） |
| 卡上模块 | `Z5APP.BIN`：v3.0.0 统一模块 156,296 B（`8ce36dc9…`）／ v2.x 主线 B113 174,244 B（`decac246…`）／ 历史线 r55 127,984 B（`b7833637…`） |
| 已验证机型 | Z 5（真机）；掩码表对 EXPEED 6 其它机型做过解密验证 |

> **主线 + 历史线**：主线（上游 B113，含宽区域 AF / LUT 实时预览 / 磨皮等；v3.0.0 起
> 统一模块合并本项目 NP3 自动导入与构图辅助）与历史线 1.9.x（本项目自有功能）。
> 固件与卡模块必须成对使用；固件版本 ≠ 项目版本。

---

## 已验证的事实（真机）

- 容器格式完全解析：20 字节头部摘要 + 12 字节未知 + 32 字节明文空格 + 目录 + 模块 + 尾部 CRC；
- 容器与模块使用同一套 XOR 掩码（周期 16 MiB），对 Z 5 / Z 6 / Z 7II / Z 50 / Z 6II / Z 8 通用；
- 模块可单独重打包：`payload + be16(crc16(payload))`，不需要外层容器摘要；
- 相机原生接受 SD 卡上的裸模块 `EG1650??.BIN`，校验模块 CRC 后写入并重启运行；
- **版本比较取文件名**：`EG1650??.BIN` 的 `??` 是次版本两位；模块内 `Ver.` 只用于显示；
- 用裸模块通道写入改过代码的模块后，版本页显示新版本且新代码在运行 ⇒ 机身侧容器摘要校验被绕过；
- 1.50 → 1.51 → 1.52 的真机阶梯已验证；1.53 起的功能补丁（码率 135 Mbps 等）亦在机上确认。

---

## 原理速览

```
文件  [0x00:0x14]  SHA1(body[0x20:] || K8)      头部摘要
      [0x14:0x20]  12 字节未知
      [0x20:...]   body（从 body 局部 0x20 起 XOR 加密）
body  [0x00:0x20]  32 个 ASCII 空格（明文哨兵）
      [0x20]       u32 模块数
      [0x24]       u32 目录长度 = 48 + 32×N
      [0x30...]    N × {名字[16], offset u32, length u32, 8 个 0}
      ...          模块首尾相接，每个模块尾 2 字节 CRC16
      end-16       2 字节包 CRC + 14 个 0
```

- **CRC16**：poly `0x1021`、init 0、不反射、无 xorout；`crc16(data || crc) == 0`；
- **XOR 掩码**：`plain[i] = cipher[i] ^ T1[i&0xFF] ^ T2[(i>>8)&0xFF] ^ T3[(i>>16)&0xFF]`；
- **摘要链**：`verify → digest_entry → KDF` 生成 K8，再算 `SHA1(body[0x20:] || K8)` 比较；
- **K8**：`ROM[0x10000088..0x90] XOR keystream`；种子在平台 ROM 里，固件镜像内没有；
- **结论**：改过的容器无法重算合法头部 ⇒ 可行路径是**裸模块**（不走容器摘要）；
- **加载基址**：`0x10020000`；**代码空洞**：模块最后 4096 B 全零，可放 stub，文件长度不变。

细节与证据：[docs/FORMAT.md](docs/FORMAT.md)、[docs/DIGEST.md](docs/DIGEST.md)。

---

## 常见问题（FAQ）

**Q1：为什么改过的容器不能直接刷？**
头部摘要是 `SHA1(body || K8)`，K8 依赖 ROM 里的 8 字节种子；种子不在固件里，静态拿不到，
所以改过的 body 无法重签。裸模块通道不校验这个摘要，因此成为可行路径。

**Q2：相机提示“1.50 → 1.50”或不更新？**
版本来自文件名的 `??`。要让相机认为有更新，文件名必须编码更高的次版本，且与模块内
`Ver.` 保持一致（如 `EG165051.BIN` + `Ver.01.51.00`）。

**Q3：刷完版本页显示没变？**
版本页只显示主/次两位，补丁位（第三段）不显示也不参与比较。以设定菜单的“固件版本”与
更新界面的“当前 → 目标”两条一起判断。

**Q4：`verify.py` 很慢？**
`crypt()` 是纯 Python 逐字节 XOR，36 MB 约需 50–60 秒；只做校验时这是正常耗时。

**Q5：扩展功能不出现？**
确认卡根有 `Z5APP.BIN`、固件是集成版、`SHUTTER/MENU.DAT` 与 `Z5LOG` 已放好。
删掉 `Z5APP.BIN` 会回到原厂行为。

**Q6：能装 APK / EXE 吗？**
不能。Z 5 是裸机 RTOS，没有 Android/Windows 运行时；可安装的“第三方软件”形态就是
自制固件模块 + 卡上模块。

---

## 开发与验证

```bash
python -m py_compile tools/*.py
python tools/verify.py <官方 Z_5_0150.bin>   # RESULT: OK
python tools/decrypt.py <官方 Z_5_0150.bin> -o a.dec
```

- 改动 `masks/` 或 `tools/z5fw.py` 后，至少跑一次 `verify` 与一次 `decrypt` 比对；
- 不要提交固件、`.dec`、密钥或个人路径；`.gitignore` 已覆盖常见后缀与目录；
- 仓库约定见 [AGENTS.md](AGENTS.md)，当前进度与已知问题见 [PLAN.md](PLAN.md)。

---

## 发布

资产与校验值：<https://github.com/11ly322/nextz5-fw/releases>

最近的版本：

| Release | 内容 |
| --- | --- |
| v3.0.0 | **B113 统一模块（p3k）**：主线 LUT/柔光/磨皮 + 本项目 NP3 自动导入、黄金/对角线构图；模块 156,296 B（`8ce36dc9…`）；照片 i 菜单第 2 页实机通过；静态验收 151/151 |
| v2.2.0 | **主线 NP3 胶片配方**：随发布提供 `NP3/FC01–FC04.NP3`，用原厂「管理优化校准 → 从卡载入」载入 C-1…C-4；固件/模块与 v2.1.0 相同 |
| v2.1.0 | **合并上游主线源码**：`upstream/wonder-lantern-z5/`（`0aef90d`，MIT）；发布资产与 v2.0.0 相同（固件/模块哈希不变） |
| v2.0.0 | **主线功能**：同步上游 B113（B108 固件 + B113 模块）；宽区域 AF 主体识别、LUT 取景预览、柔焦、美颜磨皮、i 菜单第 2 页等 |
| v1.9.2 | 机内柔光（白柔/黑柔 × 三档），独立 `柔光设置` 菜单；模块 r55（历史线） |
| v1.9.1 | 修扩展功能菜单名串位（分组菜单改用页内文本槽）；记录 29:59 调查 |
| v1.9.0 | 合并上游 B52 + LUT 分组子页、胶片日期水印、B50 唤醒修复 |

完整版本表与各版说明：[docs/releases/README.md](docs/releases/README.md)。

---

## 法律与风险

- 固件是 Nikon 的版权作品。本仓库**只包含自己写的代码与从分析中得到的事实数据**，
  不包含固件本体、解密镜像或相机 dump；
- 修改/刷入固件可能导致设备变砖、数据丢失、保修失效；风险由操作者承担；
- 部分司法辖区对规避技术措施的工具/数据有额外限制；使用前请确认当地法律；
- 本项目与尼康公司无关，未获授权或支持。详见 [NOTICE.md](NOTICE.md)。

## License 与致谢

- 本仓库自写代码以 **MIT** 发布，见 [LICENSE](LICENSE)；
- 扩展功能与卡上模块来自 **Wonder Lantern Z5 Extensions**（MIT）；模块加载器/SDK 来自
  **z5mod**（MIT）；字体来自 **Noto Sans / Noto Sans CJK SC**（OFL 1.1，见
  [licenses/OFL-Noto-CJK.txt](licenses/OFL-Noto-CJK.txt)）；
- 完整声明与署名见 [NOTICE.md](NOTICE.md)、[docs/ATTRIBUTION.md](docs/ATTRIBUTION.md)
  与 [docs/EXTENSIONS.md](docs/EXTENSIONS.md)。
