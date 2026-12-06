# 引用与许可（1.3）

> 文档状态：2026-12-06 随 v3.0.0 文档重组迁移；技术内容保持原文，最后核对日期以 git 历史为准。


本项目的卡模块、固件工具与研究结论参考了以下公开项目。我们的改动是**增量**的，
不包含对尼康固件本身的再分发；上游代码按其原许可使用。

## 1. WonderLantern/wonder-lantern-z5

- 地址：<https://github.com/WonderLantern/wonder-lantern-z5>
- 参考版本：B50，`e541fd0`（2026-12-01 进度包中的 `wonder-lantern-z5/`）
- 复用/参考内容：
  - 卡模块 `src/card_module/` 架构、菜单注入（SETUP/扩展页）、`build_map`/行槽机制；
  - `custom_disp/`、`native_level` 的 DISP 接管与水平仪绘制思路；
  - d8 取景网格扩页（`install_grid`）、网格模板 `GRID_TEMPLATE=0x1074AD10`、
    `GRID_COUNT_X/Y` 与 `FX_GRID_SITE=0x10388DCA`；
  - `vui_card.inc` 的原生 UI 重绘/绘制路径；
  - `z5mod` SDK/工具链参考（`z5mod-sdk`，`4a10790`）；
  - 研究结论：原厂网格硬件只能等距水平/垂直线，黄金比例与对角线需 CPU 叠加；
    B50 的 `PLAN.md`/`PROGRESS.md` 记录了 3×3/2×2/4×4 实机通过、对角线不可行。
- 许可：上游仓库按其自身 MIT/GPL-2.0-or-later 声明；本仓库对上游文件的使用遵循原许可。

## 2. WonderLantern/z5-qemu

- 地址：<https://github.com/WonderLantern/z5-qemu>
- 用途：Z5 QEMU 机器模型、菜单/DISP/i 面板与按键路径参考；本机在 `D:\z5-qemu`
  构建运行过，用于观察原生 UI 顺序和 d8 菜单位置。
- 我们的本地修改（仅工具，不是上游发布）：`launcher.py` 加
  `--q3-startup-assist`/`--shooting-ui-standin`；`q3_display.py` 接受启动故障标志 0/1、
  交互屏障主机时限 120s。详见 `D:\z5-qemu\HOWTO-ZH.md`。

## 3. 其它

- `youyli03/z5mod`：SDK/补丁工具参考（经 WonderLantern 的 `z5mod-sdk` 快照）。
- QEMU 10.2.4：模拟器构建依赖，按其 GPL-2.0 许可。
- xPack Arm GNU GCC 13.3.1：构建工具链。

## 4. 我们的修改

- 固件 **1.99**：把 1.96 中被错误改成 24h/4h 的 84 个 `1,799,000` 常量还原，
  修复录制一按就停；**未**解除 29:59 上限。
- 卡模块 **fix25**：
  - 自定义 DISP 页叠加 4 黄金 + 2 对角线（3px、`0xFFFFFFFF`，仅自定义 DISP 页）；
  - d8 增加 Golden/Diagonal 两行（共 6 行）；
  - Overlays 页只保留 Golden/Diagonal（同一套 bit19/bit11）；
  - 删除码率（B）菜单入口（运行期写表不可行）；
  - 主屏原生绘制经 fix13–fix18 验证不可行，已删除。
- 卡模块 **fix33**（v1.4.0）：
  - FILM 页 7 行：关闭 / FUJI400 / HP5 / 强度 / NEF写入 / Grain / Color；删除 Options 子页；
  - 质感 Standard/Fine 同时写进 NEF 的 `crd:GrainAmount`/`crd:GrainSize`（FUJI400 强度 3：32/40 与 26/34）；
  - Overlays 文字槽移到 294–299，避开照片画幅（283–286）与 FILM（288/290）的槽位重号。
- 卡模块 **fix35**（v1.5.0）：
  - 首次进入 FILM 页时用原厂「复制到相机」执行链（扫描 0x10456717、读条目 0x10456541、
    读曲线并存槽 0x104566F7、写槽 0x10456623）把卡上 `\NIKON\CUSTOMPC\*.NP3` 自动导入 C-1 起；
  - FILM → Color 的 1–4 档映射到 C-1..C-4；Off 标签显示导入个数；
  - 配方为自生成的经典 NP3 容器（0x342，含 578 字节曲线），记录结构参考 C1.50 相机自身
    写入器（MAIN 0x1020C9D6）与 justinthevoid/recipe 的公开格式笔记。
- 卡模块 **fix52**（v1.6.0）：
  - 颗粒实现（jpeg_a42/a43/a44、a48_crd）按 WonderLantern/wonder-lantern-z5（B50，e541fd0）
    原版还原，不再包含本项目 1.5 之后的颗粒实验代码；FILM 页回到上游 6 行；
  - 保留本项目新增的胶片色彩侧载：首次进 FILM 自动导入 CUSTOMPC → C-1 起，
    Color 1–4 → C-1..C-4（fix34/35 的逻辑）。
- 以上改动与 WonderLantern、尼康均无隶属关系；`camera_verified` 以实机测试记录为准。

## 5. 主线（WonderLantern B113，v2.0.0 / v2.1.0）

- 上游：<https://github.com/WonderLantern/wonder-lantern-z5>，
  `b113-20261206`（commit `0aef90db1cc987d6677d0a9bf21fd3b110193491`），MIT；
- **源码快照（v2.1.0）**：上游 `main`（`0aef90d`）的完整树合并到
  `upstream/wonder-lantern-z5/`，保留上游 `LICENSE`/`NOTICE`；只读基线，
  不含尼康固件本体；更新方式见 [upstream/README.md](../../upstream/README.md)；
- **B113 卡模块**：上游 `card/Z5APP.BIN`（174,244 B，`decac246…`）**原样转载**。
  上游源码树缺少该模块的接线代码（`main.c`/`vui_card.inc` 无 LUT/IMENU/SOFT_FOCUS/
  skin 引用），按仓库源码只能构建基础模块，因此本项目不声称重建，只转载其按 MIT
  发布的二进制；依据见 [WL_B113_SYNC.md](..\04-development\WL_B113_SYNC.md)；
- **B108 固件**：用尼康官方 `Z_5_0150.bin` + 上游 `patch.py`、`patch_data/patches.json`
  与 `src/firmware_hooks/` 在本机重建，结果 34,614,926 B，SHA-256 `2427efaa…`，
  与上游发布清单一致。文件名改为 `EG165099.BIN` 以沿用本项目 099 槽位（字节不变）；
- **九个 LUT 预设**：本项目 `tools/lut_wl3l.py` 生成，17³、每个 29,500 B，
  上游 LUT 引擎读取同一 WL3L 格式；
- 上游 `NOTICE.md` 要求不转发生成的 `EG165050.BIN`；本发布不含该文件，固件为本项目
  独立重建结果（内容与上游生成结果逐字节相同，来源与校验方法如上）。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
