# 发布记录

每个版本的说明都在本目录：`RELEASE-x.y.z.md`。资产与校验值见
[GitHub Releases](https://github.com/11ly322/nextz5-fw/releases)。

| Release | 内容 |
| --- | --- |
| [v1.0.0](https://github.com/11ly322/nextz5-fw/releases/tag/v1.0.0) | 工具链 + 固件样本（官方 1.50/1.40、1.51/1.52、1.88、1.96/1.97） |
| [v1.2.0](https://github.com/11ly322/nextz5-fw/releases/tag/v1.2.0) | **完整集成包**：1.96/1.97、`Z5Extensions-card.zip`、`INSTALL-zh.md`、上游声明、校验值 |
| [RELEASE-1.3.md](RELEASE-1.3.md) | **录制修复 + 卡模块 fix25**：固件 1.99（恢复录制、29:59 未解除）；d8/Overlays Golden+Diagonal；删除不可用的码率菜单 |
| [RELEASE-1.4.md](RELEASE-1.4.md) | **卡模块 fix33**：FILM 页改 7 行；质感 Standard/Fine 写进 NEF 的 `crd:` 颗粒；修复文字槽重号乱码 |
| [RELEASE-1.5.md](RELEASE-1.5.md) | **卡模块 fix35 + 侧载胶片配方**：`FILM → Color` 用卡上 `\NIKON\CUSTOMPC\*.NP3`，附四份配方 |
| [RELEASE-1.6.md](RELEASE-1.6.md) | **卡模块 fix52**：颗粒恢复 WonderLantern 原版实现，FILM 页回到 6 行，保留侧载配方 |
| [RELEASE-1.7.md](RELEASE-1.7.md) | **机内 3D LUT**：JPEG 编码前套 3D LUT，SETUP 两行，九个 17³ WL3L 预设 |
| [RELEASE-1.8.md](RELEASE-1.8.md) | **快速 LUT + 快速/标准切换**：参数化快速模式、`LUT算法` 行、日志环修复 |
| [RELEASE-1.9.md](RELEASE-1.9.md) | **合并上游 B52 + LUT 分组**：扩展功能分三组、胶片日期水印、B50 唤醒修复、`LUT设置` 子页 |
| [RELEASE-1.9.1.md](RELEASE-1.9.1.md) | **修扩展功能菜单名串位**：分组菜单改用页内文本槽；记录 29:59 调查（未解除） |
| [RELEASE-1.9.2.md](RELEASE-1.9.2.md) | **机内柔光**：白柔/黑柔 × 三档，独立 `柔光设置` 菜单；32 位整字混合；实测约 10 s/张 |
| [RELEASE-2.0.0.md](RELEASE-2.0.0.md) | **B113 功能线**：同步上游 B113（B108 固件 + B113 模块）；新增宽区域 AF 主体识别、机内 LUT 实时预览、机内柔焦、美颜磨皮、i 菜单第 2 页、内置汉字字库等；NP3 配方暂不支持 |
| [RELEASE-2.1.0.md](RELEASE-2.1.0.md) | **合并上游主线源码**：`upstream/wonder-lantern-z5/`（`0aef90d`，MIT）；主线/历史线定位更新；发布资产与 v2.0.0 相同 |
| [RELEASE-2.2.0.md](RELEASE-2.2.0.md) | **主线加入 NP3 胶片配方**：发布 `NP3/FC01–FC04.NP3`，用原厂「管理优化校准 → 从卡载入」载入 C-1…C-4；固件/模块与 v2.1.0 相同 |
| [RELEASE-3.0.0.md](RELEASE-3.0.0.md) | **B113 统一模块 p3k**：主线 LUT/柔光/磨皮 + 本项目 NP3 自动导入、黄金/对角线构图；`Z5APP.BIN` 156,296 B（`8ce36dc9…`）；照片 i 菜单第 2 页实机通过；静态验收 151/151 |

> 固件基础始终是官方 **C 1.50**（`Z_5_0150.bin`）。历史线 1.9.x（1.99 固件 + r55 模块，
> 含 NP3 配方）保留发布资产。**v2.0.0 起主线为上游 B113**（B108 固件 + B113 卡模块），
> v2.1.0 把上游 `main` 源码快照合并进 `upstream/`；v3.0.0 起发布 B113 统一模块 p3k
> （主线能力 + 本项目 NP3 自动导入/构图辅助），历史线资产保留。主线与历史线的固件/模块不能混搭，
> 差异见 [../MAINLINE.md](../MAINLINE.md)。刷回原厂见 [../RESTORE_STOCK.md](../RESTORE_STOCK.md)。
