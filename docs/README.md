# 文档索引

按用途分四组：格式与原理 / 刷机与恢复 / 功能说明 / 发布记录。

## 格式与原理

| 文档 | 内容 |
| --- | --- |
| [FORMAT.md](FORMAT.md) | 容器与模块格式、CRC 约定、字段表 |
| [DIGEST.md](DIGEST.md) | 头部摘要链、EXPEED 6 KDF、加载基址 |
| [PATCHES.md](PATCHES.md) | 常用补丁位：verify、900 s、24 h、码率表、代码空洞 |
| [BVR_PROTOCOL.md](BVR_PROTOCOL.md) | BVR 防抖协议研究：线格式、方法表、真机注入实验与像素变化可行性结论 |
| [WL_B113_SYNC.md](WL_B113_SYNC.md) | WonderLantern B113 同步与源码重建报告：产物哈希、构建链、上游源码接线缺失 |

## 刷机与恢复

先读 [RESTORE_STOCK.md](RESTORE_STOCK.md) 再动相机。

| 文档 | 内容 |
| --- | --- |
| [RESTORE_STOCK.md](RESTORE_STOCK.md) | **刷回原厂须知**：只刷只含 MAIN 的 `EG165050.BIN`，不要用官网整包；刷机红线与镜头兼容性 |
| [FLASHING.md](FLASHING.md) | 裸模块刷写流程：文件命名、放置位置、版本比较语义、失败判读 |
| [SAPP_RESCUE.md](SAPP_RESCUE.md) | SAPP（CA73）黑屏救援：MAIN 恢复、卡准备、错误判读（救援程序不随仓库发布） |

## 功能说明

| 文档 | 内容 |
| --- | --- |
| [EXTENSIONS.md](EXTENSIONS.md) | Z5 Extensions 全功能集成、菜单路径、已知问题与署名 |
| [B113_LINE.md](B113_LINE.md) | **B113 功能线（v2.0.0）**：与 1.99 主线并行的上游同步线，产物来源、可复现性、限制与回退 |
| [IMPORT_LUT.md](IMPORT_LUT.md) | **导入自定义 LUT**：`.cube` 转 WL3L、重采样到 17³、放卡与菜单选择、排错 |
| [LUT.md](LUT.md) | 机内 3D LUT：WL3L 格式、菜单、九预设、实现与排错 |
| [SOFT_FOCUS.md](SOFT_FOCUS.md) | 机内柔光：白柔/黑柔算法、菜单、配置、性能与已知问题 |
| [ATTRIBUTION.md](ATTRIBUTION.md) | 第三方代码、字体与数据的署名 |

## 发布记录

| 文档 | 内容 |
| --- | --- |
| [releases/README.md](releases/README.md) | 版本一览与各版本说明入口 |
