# 文档中心

这里是 NextZ5 全部文档的唯一入口。根目录 [README.md](../README.md) 是项目门户；本页负责导航与阅读顺序。

当前发布版本：**v4.1.0 预发布**（C140 + NP3 自动导入 + 黄金/对角线构图，269,144 B / `9e53eba2…`；未实机验证）；稳定版 **v4.0.0**（上游 C140，276,884 B / `5b48b7f9…`）。固件基线为官方 C 1.50；主线固件为 C125（以 `EG165099.BIN` 分发），旧主线为 v3.0.0（B108 + p3k），历史线为 1.9.x。**主线/旧主线/历史线的固件与模块不能混搭。**

> ⚠️ 刷机、刷回原厂之前，先读 [02-flashing/RESTORE_STOCK.md](02-flashing/RESTORE_STOCK.md)。恢复原厂只能用只含 MAIN 的 `EG165050.BIN`，不要用尼康官网整包。

## 按角色阅读

### 相机用户（安装 / 刷回原厂 / 用功能）

1. 根 [README.md](../README.md) 的安全警告；
2. [02-flashing/RESTORE_STOCK.md](02-flashing/RESTORE_STOCK.md)（必须先读）；
3. [02-flashing/FLASHING.md](02-flashing/FLASHING.md)（裸模块刷写流程）；
4. [03-features/EXTENSIONS.md](03-features/EXTENSIONS.md) → [LUT.md](03-features/LUT.md) / [IMPORT_LUT.md](03-features/IMPORT_LUT.md) / [SOFT_FOCUS.md](03-features/SOFT_FOCUS.md)；
5. [05-releases/README.md](05-releases/README.md) 找到对应版本与资产。

### 工具链开发者（解析 / 重打包 / 校验）

1. [01-format/FORMAT.md](01-format/FORMAT.md) → [DIGEST.md](01-format/DIGEST.md) → [PATCHES.md](01-format/PATCHES.md)；
2. [04-development/TOOLING.md](04-development/TOOLING.md)（工具用途/参数/示例）；
3. [04-development/CODE_STRUCTURE.md](04-development/CODE_STRUCTURE.md)（仓库与脚本结构）；
4. [04-development/CONTRIBUTING.md](04-development/CONTRIBUTING.md)（边界、测试、发布）；
5. 对应脚本源码在 `tools/`。

### 维护者

1. [AGENTS.md](../AGENTS.md)（仓库约定）；
2. [04-development/CONTRIBUTING.md](04-development/CONTRIBUTING.md)（发布流程与红线）；
3. [04-development/TOOLING.md](04-development/TOOLING.md)；
4. [04-development/PLAN.md](04-development/PLAN.md)（进度与已知问题）；
5. [04-development/WL_B113_SYNC.md](04-development/WL_B113_SYNC.md)（主线同步与源码重建记录）。

## 全部文档

### 01-format：格式与原理

| 文档 | 用途 |
| --- | --- |
| [01-format/README.md](01-format/README.md) | 本组导航与数据流图 |
| [FORMAT.md](01-format/FORMAT.md) | 容器与模块格式、目录项、CRC16、XOR 掩码、重打包 |
| [DIGEST.md](01-format/DIGEST.md) | 头部摘要链、EXPEED 6 KDF、加载基址 |
| [PATCHES.md](01-format/PATCHES.md) | 常用补丁位：verify、长曝光、录制上限、码率表、代码空洞 |

### 02-flashing：刷机与恢复

| 文档 | 用途 |
| --- | --- |
| [02-flashing/README.md](02-flashing/README.md) | 刷机安全流程（前/中/后/失败） |
| [RESTORE_STOCK.md](02-flashing/RESTORE_STOCK.md) | **刷回原厂必读**：只刷只含 MAIN 的 `EG165050.BIN` |
| [FLASHING.md](02-flashing/FLASHING.md) | 裸模块文件名、放置、版本比较、校验与失败判读 |
| [SAPP_RESCUE.md](02-flashing/SAPP_RESCUE.md) | SAPP（CA73）黑屏救援：边界与实测记录 |

### 03-features：功能说明

| 文档 | 用途 |
| --- | --- |
| [03-features/README.md](03-features/README.md) | 功能矩阵与阅读顺序 |
| [EXTENSIONS.md](03-features/EXTENSIONS.md) | Z5 Extensions 集成包：功能、安装、卡上格式、故障排查 |
| [MAINLINE.md](03-features/MAINLINE.md) | 主线 WonderLantern C140：源码快照、产物来源、自有能力移植与回退 |
| [LUT.md](03-features/LUT.md) | 机内 3D LUT：WL3L、菜单、预设、实现与排错 |
| [IMPORT_LUT.md](03-features/IMPORT_LUT.md) | 自定义 LUT 导入：`.cube` → WL3L、放卡、机内选择 |
| [SOFT_FOCUS.md](03-features/SOFT_FOCUS.md) | 机内柔光：白柔/黑柔、菜单、性能与已知问题 |

### 04-development：开发与维护

| 文档 | 用途 |
| --- | --- |
| [04-development/README.md](04-development/README.md) | 本组导航 |
| [TOOLING.md](04-development/TOOLING.md) | 12 个工具的用途、依赖、参数、示例、输出与注意 |
| [CODE_STRUCTURE.md](04-development/CODE_STRUCTURE.md) | 仓库结构、z5fw 库与 CLI、数据文件 |
| [CONTRIBUTING.md](04-development/CONTRIBUTING.md) | 贡献边界、代码检查、测试、发布流程 |
| [PLAN.md](04-development/PLAN.md) | 进度、已知问题、下一步候选、风险记录 |
| [WL_B113_SYNC.md](04-development/WL_B113_SYNC.md) | WonderLantern B113 同步与源码重建报告 |
| [C140_PORT.md](04-development/C140_PORT.md) | C140 上移植 NP3 自动导入/构图：补丁、槽/ID/位、复现构建 |

### 05-releases：发布记录

| 文档 | 用途 |
| --- | --- |
| [05-releases/README.md](05-releases/README.md) | 版本一览（历史线 / 主线 / 统一版）与各版说明入口 |
| `05-releases/RELEASE-*.md` | 单版本发布说明（文件名保持原样） |

### 06-research：研究记录

| 文档 | 用途 |
| --- | --- |
| [06-research/README.md](06-research/README.md) | 本组导航 |
| [BVR_PROTOCOL.md](06-research/BVR_PROTOCOL.md) | BVR 防抖协议、线格式、真机实验与像素变化可行性结论 |
| [RECORDING_LIMIT.md](06-research/RECORDING_LIMIT.md) | 录制上限 29:59 的调查记录 |

### 07-legal：许可与署名

| 文档 | 用途 |
| --- | --- |
| [07-legal/README.md](07-legal/README.md) | 本组导航 |
| [ATTRIBUTION.md](07-legal/ATTRIBUTION.md) | 第三方代码、字体与数据的署名 |

## 文档维护规则

- 新增、移动、改名文档时，同步更新本页表格与相关目录的 README；
- 内部链接一律用相对路径；移动后运行链接检查，要求 0 失效；
- 文件名用 ASCII、大写 + 下划线；发布记录固定为 `05-releases/RELEASE-x.y.z.md`；
- 不写本机绝对路径、未实测的耗时/成功率/兼容性；相机结论注明日期与范围；
- 历史文档保留原始事实，只更新导航与链接；不确定的内容标注“待确认”。
