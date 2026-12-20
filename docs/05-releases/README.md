# 发布记录

每个版本的说明在本目录：`RELEASE-x.y.z.md`。资产与校验值在
[GitHub Releases](https://github.com/11ly322/nextz5-fw/releases)。

固件基础始终是官方 **C 1.50**（`Z_5_0150.bin`）。**v2.0.0 起主线为上游 WonderLantern B113**
（B108 固件 + B113 卡模块）；**v3.0.0 起发布统一模块 p3k**（主线能力 + 本项目 NP3 自动导入/构图辅助）；**v4.0.0 起升级到上游 C140**（C125 固件 + C140 模块，实况照片/像素位移/L84 LUT）；**v4.1.0 为 C140 移植 NP3/构图的预发布（未实机）**。
历史线 1.9.x（1.99 固件 + r55 模块）保留发布资产。**主线与历史线的固件/模块不能混搭。**

## 历史线 1.x

| 版本 | 内容 |
| --- | --- |
| [1.3](RELEASE-1.3.md) | 录制修复 + 卡模块 fix25；d8/Overlays Golden+Diagonal；删除不可用的码率菜单 |
| [1.4](RELEASE-1.4.md) | 卡模块 fix33：FILM 页改 7 行；质感写进 NEF 的 `crd:` 颗粒；修复文字槽重号乱码 |
| [1.5](RELEASE-1.5.md) | 卡模块 fix35 + 侧载胶片配方：`FILM → Color` 用卡上 `NIKON\CUSTOMPC\*.NP3` |
| [1.6](RELEASE-1.6.md) | 卡模块 fix52：颗粒恢复 WonderLantern 原版实现，FILM 页回到 6 行 |
| [1.7](RELEASE-1.7.md) | 机内 3D LUT：JPEG 编码前套 LUT，SETUP 两行，九个 17³ WL3L 预设 |
| [1.8](RELEASE-1.8.md) | 快速 LUT + 快速/标准切换；`LUT算法` 行；日志环修复 |
| [1.9](RELEASE-1.9.md) | 合并上游 B52 + LUT 分组；扩展功能分三组；胶片日期水印；B50 唤醒修复 |
| [1.9.1](RELEASE-1.9.1.md) | 修扩展功能菜单名串位；记录 29:59 调查（未解除） |
| [1.9.2](RELEASE-1.9.2.md) | 机内柔光（白柔/黑柔 × 三档）；独立 `柔光设置` 菜单；实测约 10 s/张 |

## 主线 2.x

| 版本 | 内容 |
| --- | --- |
| [2.0.0](RELEASE-2.0.0.md) | 同步上游 B113（B108 固件 + B113 模块）：宽区域 AF 主体识别、LUT 实时预览、柔焦、美颜磨皮、i 菜单第 2 页等；NP3 配方暂不支持 |
| [2.1.0](RELEASE-2.1.0.md) | 合并上游主线源码快照 `upstream/wonder-lantern-z5/`（`0aef90d`，MIT）；发布资产与 v2.0.0 相同 |
| [2.2.0](RELEASE-2.2.0.md) | 主线加入 NP3 胶片配方（原厂「管理优化校准 → 从卡载入」C-1…C-4）；固件/模块与 v2.1.0 相同 |

## 统一版 3.x / 主线 4.x

| 版本 | 内容 |
| --- | --- |
| [4.1.0（预发布）](RELEASE-4.1.0.md) | C140 移植恢复 NP3 自动导入与黄金/对角线构图；`Z5APP.BIN` 269,144 B（`9e53eba2…`）；未实机验证；源码补丁与复现见 [C140_PORT](../04-development/C140_PORT.md) |
| [4.0.0](RELEASE-4.0.0.md) | **同步上游 C140**：C125 固件 + C140 模块（276,884 B / `5b48b7f9…`）；实况照片、像素位移、L84 LUT；**不含** NP3 自动导入/黄金构图（留在 v3.0.0）；B82 连拍定格需 C125 固件 |
| [3.0.0](RELEASE-3.0.0.md) | **B113 统一模块 p3k**：主线 LUT/柔光/磨皮 + 本项目 NP3 自动导入、黄金/对角线构图；`Z5APP.BIN` 156,296 B（`8ce36dc9…`）；照片 i 菜单第 2 页实机通过；静态验收 151/151 |

## 更早版本（仅 GitHub Release）

| 版本 | 内容 |
| --- | --- |
| [v1.0.0](https://github.com/11ly322/nextz5-fw/releases/tag/v1.0.0) | 工具链 + 固件样本（官方 1.50/1.40、1.51/1.52、1.88、1.96/1.97） |
| [v1.2.0](https://github.com/11ly322/nextz5-fw/releases/tag/v1.2.0) | 完整集成包：1.96/1.97、`Z5Extensions-card.zip`、`INSTALL-zh.md`、上游声明、校验值 |

> 发布说明中的“已验证/未验证”、耗时与兼容性状态均为当次记录，保持原文。刷回原厂见
> [../02-flashing/RESTORE_STOCK.md](../02-flashing/RESTORE_STOCK.md)；主线差异见
> [../03-features/MAINLINE.md](../03-features/MAINLINE.md)。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
