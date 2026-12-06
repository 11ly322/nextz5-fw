# Z5 扩展 2.1：合并上游主线源码（WonderLantern B113）

> 历史发布说明：内容保持原文；链接已随文档重组更新，资产以 GitHub Release 为准。


> 本版**不改变固件与卡模块**：发布资产与 v2.0.0 相同（哈希一致），已经安装 v2.0.0
> 的用户不需要重刷。本版把上游主线的完整源码合并进仓库，并统一主线/历史线的表述。

## 1. 本版做了什么

- 把 **WonderLantern/wonder-lantern-z5** 上游 `main` 的完整源码快照合并进
  `upstream/wonder-lantern-z5/`：
  commit `0aef90db1cc987d6677d0a9bf21fd3b110193491`（2026-12-06），MIT，
  200 个文件、约 4 MB（`src/`、`patch_data/`、`patch.py`、`card/`、`docs/`、`tests/`、
  `tools/`、`licenses/`；不含尼康固件本体/解密镜像/dump）。
- 定位更新：**WonderLantern B113 为主线**（v2.0.0 起）；1.9.x（1.99 固件 + r55 模块，
  含 NP3 胶片配方）改为**历史线**，发布资产保留。
- 文档与落地页同步：新增 [docs/03-features/MAINLINE.md](..\03-features\MAINLINE.md)，更新 README、PLAN、
  NOTICE/ATTRIBUTION、发布索引与 index.html。

## 2. 发布资产（与 v2.0.0 相同）

| 资产 | 说明 | SHA-256 |
| --- | --- | --- |
| `EG165099.BIN` | 主线固件 B108：34,614,926 B，内部 `Ver.01.50.01` | `2427efaaca7ed4f6d98d08f5757d2b9b52ba6de731bd8383498aae4f3073814f` |
| `Z5APP.BIN` | 主线卡模块 B113：174,244 B（上游 MIT 二进制） | `decac24659e4d1881bdfee6a8c84081da2c6670e04582307438a8c16dae6f29b` |
| `1.WL3L … 9.WL3L` | 九个机内 LUT 预设（17³，每个 29,500 B） | 见 `SHA256SUMS.txt` |

固件由本项目用官方 `Z_5_0150.bin` + 上游公开补丁数据重建，哈希与上游发布清单一致；
模块为上游按 MIT 发布的二进制原样转载（上游源码缺接线，无法重建，见
[WL_B113_SYNC.md](..\04-development\WL_B113_SYNC.md)）。

## 3. 上游源码的更新方式

```sh
# 在本地克隆 WonderLantern/wonder-lantern-z5 后
git archive --format=tar origin/main -o wl-main.tar
# 解包并整体替换 upstream/wonder-lantern-z5/
```

更新后同步 `upstream/README.md` 的 commit/日期与 `docs/03-features/MAINLINE.md` 的版本说明。

## 4. 验证范围（如实说明）

- 源码快照与上游 `main`（`0aef90d`）逐文件一致；
- 固件/模块哈希与 v2.0.0、上游 `b113-20261206` 清单一致；
- 本版**没有新增实机验证**：B113 组合仍沿用上游作者的实机结果，B113 的 LUT 双排
  拨轮条上游标注 `camera_verified: false`；本项目未在相机上重新刷写复验。

## 5. 回退

- 回历史线：刷 v1.9.2 的 `EG165099.BIN`（内部 01.99.00）+ 其 `Z5APP.BIN`；
- 回原厂：用工具生成的只含原厂 MAIN 的 `EG165050.BIN`，不要用尼康官网整包。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
