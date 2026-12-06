# SAPP 救援：Z5 MAIN 黑屏恢复（CA73）

<!-- risk-banner -->
<div style="background:#fdedec;border-left:4px solid #c0392b;padding:12px 16px;margin:16px 0;">
⚠️ <strong>刷机有风险，请先读完再动手。</strong> 操作前确认已读 <a href="RESTORE_STOCK.md">刷回原厂指南</a>；<strong>刷机中不要关机、不要取电池</strong>。失败时按 <a href="SAPP_RESCUE.md">救援/恢复文档</a> 处理。
</div>


> 文档状态：2026-12-06 随 v3.0.0 文档重组迁移；技术内容保持原文，最后核对日期以 git 历史为准。


2026-12-04 在一台 Z 5 上实机成功一次。适用于：**刷入错误 MAIN 后黑屏、无菜单、USB 不识别、官方恢复卡也无效，但三键能进 SAPP** 的情况。

这不是通用刷机工具，也不是“永不砖”的保险。SAPP 进不去时，只能走维修/硬件 NOR 恢复。

---

## 1. 需要的两个文件

| 文件 | 大小 | SHA-256 | 说明 |
| --- | --- | --- | --- |
| `SAPP.BIN` | 15,384 B | `e5ae4873f19ec9b0f9cbccbc8479b3fb78cf3e2a3603057eb289b79d58d6f7a3` | CA73 救援程序；本仓库只保留本文档，不提供该二进制；屏幕标题 `Z5 MAIN RESCUE` |
| `Z5MAIN.BIN` | 34,603,578 B | `1d9742a951ea8a8ebe695fa9bb1f29a3be73e16dfe4a8372d997e903bbc58e98` | 官方 1.50 的 MAIN 模块（含自身 2 B CRC） |

**`SAPP.BIN` 不随本仓库/Release 发布（只保留本文档与哈希）；`Z5MAIN.BIN` 也不在。**

- `Z5MAIN.BIN` 是尼康官方固件，不能随仓库分发。请从你自己合法取得的官方 `Z_5_0150.bin` 中取出 MAIN；大小和 SHA-256 必须与上表一致。
- `SAPP.BIN` 是预先构建的救援程序；本仓库不再提供该文件。使用前核对上表哈希，不要用来源不明的副本。

不要把 `Z5MAIN.BIN` 改名成 `EG1650??.BIN` 走普通更新路径；SAPP 直接读卡根 `A:\Z5MAIN.BIN`。

---

## 2. 准备救援卡

1. 用相机卡槽 1 的卡；卡能被电脑正常读写。
2. 卡根目录只放这两个文件：

```text
SAPP.BIN
Z5MAIN.BIN
```

3. 卡根**不要**放 `Z5APP.BIN`。建议把 `EG165099.BIN` 等固件文件也移出卡根，避免误触普通更新。
4. 电脑上核对哈希：

```powershell
Get-FileHash SAPP.BIN,Z5MAIN.BIN -Algorithm SHA256
```

哈希不对就不要上机。

---

## 3. 进入 SAPP

1. 相机**关机**，装好卡（卡槽 1）。
2. 按住 **OK + 放大 + 菜单** 三个键不放。
3. 装入电池。
4. 保持按住约 2–3 秒，再松开。
5. 等待屏幕出现：

```text
Z5 MAIN RESCUE        CA73
```

如果出现菜单，选：

```text
[>>] COMPARE / REWRITE MAIN
```

如果 SAPP 已经自动开始写，**不要按任何键**。

---

## 4. 写入过程

屏幕会显示：

```text
READING THE CARD...
READING Z5MAIN.BIN...
COMPARING MAIN WITH THE FILE...
WRITING BLOCK x OF 27
DO NOT POWER OFF
```

- 全程**不要拔电池、不要拔卡、不要按键**。
- 等进度到 `27 OF 27`。
- 正常结束会显示：

```text
RESTORED TO STOCK, BLOCKS: ...
STARTING CAMERA...
```

相机会自己重启，版本页回到 **C 1.50**。

> 如果文件已经是官方 1.50，可能显示 `ALREADY STOCK C1.50, NOTHING WRITTEN`，随后交接给相机；这也算正常。

---

## 5. 错误判读

SAPP 会显示以下错误之一：

| 屏幕 | 含义 | 处理 |
| --- | --- | --- |
| `ERROR 1: CARD NOT READ` | 卡没读到 | 换卡/重新插卡；确认卡根有 `Z5MAIN.BIN` |
| `ERROR 2: Z5MAIN.BIN NOT STOCK C1.50` | 文件不是官方 1.50 MAIN，或哈希/大小不对 | 换正确的 `Z5MAIN.BIN`；不要用改过的 MAIN |
| `ERROR 3: WRITE FAILED` | 写入失败 | 按屏幕提示断电再试；不要连续多次 |
| `ERROR 4: BLOCK RANGE REFUSED` | 块范围被保护逻辑拒绝 | 不要绕过；检查文件/机型 |
| `ERROR 5: UNKNOWN BOOTLOADER` | 引导版本不认识 | 停止，走维修 |
| `BOOT BLOCK READ-BACK CHANGED` | 引导块回读变化 | 立即按屏幕提示断电，停止 |
| `NOTHING WRITTEN. PULL THE BATTERY` | 没有写入 | 可以拔电池；检查文件和卡 |
| `STOPPED - BATTERY MAY BE REMOVED` | 已停止 | 按提示拔电池 |

出现 `DO NOT POWER OFF` 时必须等，不要因为看起来卡住就拔电池。

---

## 6. 恢复后清理

1. 关机，取出卡。
2. 把 `SAPP.BIN`、`Z5MAIN.BIN` 移出卡根（例如放到 `SAPP_BACKUP/`）。
3. 确认卡根没有 `Z5APP.BIN`，也没有要误刷的 `EG165099.BIN`。
4. 正常开机，确认：
   - 版本页 `C 1.50`；
   - 能拍照、回放、进菜单；
   - 卡上的照片仍在。

恢复后是**官方 1.50**，所有自制扩展功能都不在。要回到自定义版本，按对应 Release 的刷写流程重新刷；不要使用导致这次黑屏的实验固件。

---

## 7. 边界

- SAPP 能进，才有这条路；三键进不去时，软件恢复就结束了。
- 项目在 Ca70 上遇到过“造砖后三键进不去”，所以 SAPP **不是安全网**。
- 本流程只恢复 MAIN；引导区/其它子模块由 SAPP 自己的保护逻辑处理，不是通用 NOR 刷写器。
- 不要用来源不明的 `Z5MAIN.BIN`；错误 MAIN 会再次黑屏。
- 刷写有风险；只在自有设备上操作，风险自担。详见 [NOTICE.md](..\..\NOTICE.md)。

---

## 8. 实测记录（2026-12-04）

- 现象：错误 MAIN 探针刷入后开机黑屏、无菜单；不插卡同样；官方 1.50 恢复卡不读；USB 不枚举。
- 救援：`SAPP.BIN` + 官方 1.50 `Z5MAIN.BIN`，卡槽 1，OK + 放大 + 菜单，写 27 块。
- 结果：`STARTING CAMERA`，重启后 C 1.50，可进菜单、拍照。
- `camera_verified: true`（仅指这次恢复流程；不是实验功能成功）。

这次记录同时说明：5a 探针的实验路径（4096 B 代码空洞）不可用，相关实验已停止。
---

<!-- doc-footer -->
**下一步：** [继续阅读](README.md) · [返回文档中心](../README.md)
