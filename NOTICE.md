# NOTICE

本文件说明 NextZ5 的版权边界、商标关系、第三方来源与使用风险。
与 [LICENSE](LICENSE)（MIT）配合阅读。

## 1. 独立项目与商标

- NextZ5 是**独立研究项目**，与尼康公司（Nikon Corporation）无任何隶属、授权、认可或支持关系。
- “Nikon”“Z 5”“EXPEED”等名称是其各自权利人的商标，本项目仅在描述兼容性时使用。
- 本项目不主张对上述商标的任何权利；请勿把本项目误认为官方工具。

## 2. 固件与数据

- 本仓库**不包含**以下内容：
  - Nikon 官方固件（原始或修改后）；
  - 解密后的完整镜像（`.dec`）；
  - 相机内存 dump、NAND/固件转储；
  - 厂商私钥、签名密钥或任何认证凭据。
- 本仓库包含的**事实数据**：
  - `masks/z5_xor_tables.json`：从固件中恢复的 XOR 掩码常量（`T1/T2/T3` 各 256 字节）。
    它是**对称掩码**，不是非对称私钥；单独持有它无法重建固件，只能配合用户自备的官方
    升级包完成解密/校验。掩码来源与自检值记录在 JSON 的 `sources` 与 `self_check` 字段。
  - `docs/01-format/PATCHES.md` 中的十六进制片段**最长 8 字节**，仅用于说明补丁位置与效果；
    不构成可还原的固件代码。
  - 各文档中的偏移、地址、结构字段：均为分析得到的事实数据。
- 固件版权归尼康所有。请只在你**合法取得**的官方固件上、在你**拥有**的设备上使用本工具，
  并遵守尼康的软件许可条款与当地法律。
- 本仓库**不会**提供、镜像或链接官方固件的下载；请自行从尼康官网获取。

## 3. 使用风险

- 修改固件、刷入自制模块可能导致：设备变砖、数据丢失、保修失效、相机功能异常。
- 刷写过程中的断电、拔卡、电量不足都会放大风险。
- 风险由操作者自行承担；作者与本项目贡献者不对任何直接或间接损失负责。
- 建议：刷写前备份官方固件与卡上文件；保持电量充足；不要在重要拍摄任务前尝试。

## 4. 第三方来源与许可

### 4.1 Z5 Extensions（扩展功能与卡上模块）

- 来源：<https://github.com/WonderLantern/wonder-lantern-z5>（B47，commit `fbba9a6`；
  1.3 另参考 B50，`e541fd0` 的 d8 网格扩页、`custom_disp`/`native_level`、VUI 与
  `z5mod-sdk` 快照）
- 许可：MIT，Copyright (c) 2026 Z5 Extensions contributors
- 内容：固件钩子数据（`patches.json`）、卡上模块 `Z5APP.BIN`、默认快门音效 `1.WAV`–`5.WAV`
- **上游限制**：其 `NOTICE.md` 明确要求不要分发它生成的 `EG165050.BIN`。
  本项目发布的 `EG165096.BIN` 是用其公开补丁数据在本机**独立重建**的合并件，
  来源、差异与校验方法见 [docs/03-features/EXTENSIONS.md](docs/03-features/EXTENSIONS.md)。
- 本仓库随 Release 分发上游的 `Z5APP.BIN` 与音效，并附其 `LICENSE`/`NOTICE` 副本
  （`UPSTREAM-LICENSE.txt`、`UPSTREAM-NOTICE.md`），以满足署名要求。
- v2.0.0（主线）：卡模块 `card/Z5APP.BIN`（174,244 B，`decac246…`）为上游按 MIT
  发布的二进制**原样转载**（上游源码树缺接线代码，未重建）；B108 固件
  （`2427efaa…`）用上游公开补丁数据在本机重建，以 `EG165099.BIN` 分发。
- v2.1.0：上游 `main`（`0aef90d`）的完整源码快照合并到 `upstream/wonder-lantern-z5/`，
  按上游 MIT 许可保留其 `LICENSE`/`NOTICE`。该快照只作只读基线，不含尼康固件本体。
  详见 [docs/03-features/MAINLINE.md](docs/03-features/MAINLINE.md)、[upstream/README.md](upstream/README.md)。

### 4.2 z5mod（模块加载器 / SDK / 构建期解码器）

- 来源：<https://github.com/youyli03/z5mod>
- 许可：MIT，Copyright (c) 2026 z5mod contributors
- 用途：卡上模块的加载器与 SDK；构建期用于解码官方固件的容器。
- 卡上模块 `Z5APP.BIN` 中链接了 z5mod 的代码，分发时保留其 MIT 声明。

### 4.3 Noto 字体

- Noto Sans（The Noto Project Authors，SIL OFL 1.1）：电量百分比数字，离线渲染为点阵。
- Noto Sans CJK SC（Adobe / Google，SIL OFL 1.1）：卡上模块运行时补充的五个简体字形。
- 许可证全文见上游 `licenses/OFL-Noto-CJK.txt`；分发卡上模块时同样适用。

### 4.4 研究参考（未复制代码）

- wonder-lantern-z30：水平仪页直方图、网格参数、照片斑马纹的实现思路。
- WonderLantern-z6：自定义快门声与取景辅助的设计思路。
- z7-qemu / z6-qemu / z7ii-qemu：开发期模拟器的思路参考。

以上仅作研究参考，本仓库未复制其代码。

### 4.5 z5-qemu（模拟器参考，1.3）

- 来源：<https://github.com/WonderLantern/z5-qemu>，许可 GPL-2.0-or-later。
- 用途：Z5 QEMU 机器模型、菜单/DISP/i 面板与按键路径参考；本机构建运行过，
  仅用于观察原生 UI 顺序和 d8 菜单位置。
- 我们在本地对工具做了少量修改（`launcher.py` 的 startup-assist 参数、
  `q3_display.py` 的启动故障标志与交互屏障时限）；这些修改不改变上游模型代码的许可，
  也不随本项目 Release 分发。
- 详细来源与修改见 [docs/07-legal/ATTRIBUTION.md](docs/07-legal/ATTRIBUTION.md)。

## 5. 许可范围

| 对象 | 许可 |
| --- | --- |
| 本仓库自写代码与文档 | MIT（见 [LICENSE](LICENSE)） |
| 卡上模块 `Z5APP.BIN` 及音效 | MIT（Z5 Extensions contributors），随附上游声明 |
| 1.3 的 d8 网格/custom_disp/VUI 上游源码 | MIT（WonderLantern/wonder-lantern-z5，B50） |
| z5-qemu 模型与工具 | GPL-2.0-or-later（WonderLantern/z5-qemu）；本项目不分发其二进制 |
| 字体点阵/字形 | SIL OFL 1.1（Noto / Noto CJK） |
| Nikon 固件 | **不属于本项目许可范围**，版权归尼康 |

MIT 许可仅覆盖“软件”本身，不授予任何固件版权或商标使用权。

## 6. 合规与联系

- 如你是权利人，认为本仓库内容侵犯你的权益，请通过 GitHub Issues 联系，我们会在核实后处理。
- 本项目不鼓励、也不支持任何违反当地法律或设备许可条款的用法。
- 部分地区对“规避技术措施”的工具与数据有额外限制；下载或使用前请自行确认合法性。

## 7. 免责声明

本项目按“现状”提供，不附带任何明示或暗示担保，包括但不限于适销性、特定用途适用性
与不侵权担保。作者与贡献者不对使用本工具造成的任何后果负责。
