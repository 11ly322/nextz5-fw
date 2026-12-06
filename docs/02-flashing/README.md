# 02-flashing：刷机与恢复

<!-- risk-banner -->
<div style="background:#fdedec;border-left:4px solid #c0392b;padding:12px 16px;margin:16px 0;">
⚠️ <strong>刷机有风险，请先读完再动手。</strong> 操作前确认已读 <a href="RESTORE_STOCK.md">刷回原厂指南</a>；<strong>刷机中不要关机、不要取电池</strong>。失败时按 <a href="SAPP_RESCUE.md">救援/恢复文档</a> 处理。
</div>


**本组文档涉及真实设备操作。先读安全流程，再动相机。**

## 文件

| 文档 | 内容 |
| --- | --- |
| [RESTORE_STOCK.md](RESTORE_STOCK.md) | **刷回原厂必读**：为什么只能刷只含 MAIN 的 `EG165050.BIN`、完整包的风险、刷机前/中/后检查、镜头兼容性 |
| [FLASHING.md](FLASHING.md) | 裸模块刷写：文件命名 `EG1650??.BIN`、放置位置、版本比较语义、校验值、失败与恢复 |
| [SAPP_RESCUE.md](SAPP_RESCUE.md) | SAPP（CA73）救援：适用边界、卡准备、错误判读、实测记录 |

## 安全流程（摘要）

### 刷机前

- 电池充满；使用你**自己拥有**的相机；
- 只用一个固件文件，放卡根；
- 取下第三方镜头，装尼康镜头或机身盖；
- 读一遍 [RESTORE_STOCK.md](RESTORE_STOCK.md)，确认恢复路径可用；
- 记住：恢复原厂只能用安装器生成的 `EG165050.BIN`（只含 MAIN），**不要用尼康官网整包**。

### 刷机中

- 不关机、不取电池、不取卡、不按键；
- 进度长时间不动时继续等待，拍照记录并联系维护者，**不要拔电池**；
- 官方整包会重写 EX / VR / 触摸等副处理器（在进度第 1 格），中断可能导致不可软件恢复的损坏。

### 刷机后

- 按 [FLASHING.md](FLASHING.md) 核对版本页与功能；
- 首次启动若需完全断电，按文档说明执行；
- 保留原固件与恢复文件，确认可回退。

### 失败与恢复

- 更新页报文件无效：查 [FLASHING.md](FLASHING.md) 的失败判读；
- 黑屏、无菜单、USB 不识别：查 [SAPP_RESCUE.md](SAPP_RESCUE.md)；三键进不去说明超出 SAPP 范围；
- SAPP 只能恢复 MAIN；EX 损坏无法用它修复。

> 本组不提供官方固件下载或镜像；你需要自备官方升级包，并只在自有设备上操作。
---

<!-- doc-footer -->
**下一步：** [继续阅读](FLASHING.md) · [返回文档中心](../README.md)
