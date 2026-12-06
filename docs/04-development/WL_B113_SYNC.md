# WonderLantern B113 同步与源码重建报告

> 文档状态：2026-12-06 随 v3.0.0 文档重组迁移；技术内容保持原文，最后核对日期以 git 历史为准。


日期：2026-12-06。对象：https://github.com/WonderLantern/wonder-lantern-z5（C 1.50 线）

## 1. 已核验产物

| 产物 | SHA-256 | 来源 |
| --- | --- | --- |
| B113 卡模块 `card/Z5APP.BIN` | `decac24659e4d1881bdfee6a8c84081da2c6670e04582307438a8c16dae6f29b`（174,244 B） | 上游仓库预编译，与 `patch_data/patches.json` 一致 |
| B113 固件（B108） | `2427efaaca7ed4f6d98d08f5757d2b9b52ba6de731bd8383498aae4f3073814f`（34,614,926 B） | 本机 `patch.py` 由官方 `Z_5_0150.bin` 生成，与 manifest 一致 |
| 构建基线 MAIN | `6389847f5ae1e65fb8b06569bde48252486ec1818041b076b03263c562b604bf` | `portrait-test-119` tag 的 `patch.py` 生成，与 `compatibility.json` 一致 |

## 2. 源码构建链已打通（本机）

按上游文档准备：官方 `Z_5_0150.bin` → 基线 MAIN `6389847f`；z5mod 基线提交 `8cf0fb4` + 仓库 `z5mod-sdk.patch`。构建命令：

```sh
python src/card_module/build.py --sdk <patched-sdk> --firmware <baseline-MAIN> -o build/z5app/Z5APP.BIN
```

本机（GCC 13.3.1）构建成功，产物 73,320 B，SHA-256 `9c2246dfe75936556ba5a900ce7b5637db5cbb8690defe2ec1cea913f4e1eb40`，构建检查 0 违规。

## 3. 上游三处不一致（已定位，均可修）

1. `src/card_module/custom_disp/compatibility.json` 未登记 B113 新固件 `2427efaa…`，构建器报 `repository firmware version changed; re-audit the port`。
2. `src/card_module/custom_disp/sdk_sources.json` 中 `tools/imgcheck.py`、`tools/z5build.py` 的固定哈希与仓库自带 `z5mod-sdk.patch` 的产物不符（固定值过期）。
3. Windows 中文路径下 `build.py` 用 `text=True` 解码 objdump 输出会崩溃（objdump 回显 GBK 路径字节）；以 ASCII 盘符映射 + `errors='replace'` 可复现构建。

## 4. 致命问题：B113 功能源码没有接线

- 发布提交 `840284e` 新增了 `lut/`、`imenu/`、`soft_focus/`、`skin_softening/` 全部 `.inc/.h` 文件与 174,244 B 成品模块；
- 但 `main.c`、`vui_card.inc` 的 diff 为空，整个源码树对 `LUT`、`IMENU`、`SOFT_FOCUS`、`f5_`、`skin` 的引用次数为 **0**；
- 因此按仓库源码只能编出 73,320 B 的基础模块，**无法复现 174,244 B 的 B113 功能模块**。发布模块来自作者本地未提交的接线代码。

## 5. 结论与后续

- 源码无法复现 B113 功能模块（接线代码不在仓库）；本报告之前仅发布研究文档。
- **2026-12-06 更新：主线采用 WonderLantern B113**（v2.0.0 起；v2.1.0 合并上游源码快照，
  见 [MAINLINE.md](..\03-features\MAINLINE.md)、[RELEASE-2.0.0.md](..\05-releases\RELEASE-2.0.0.md)）：
  - 固件：本机用官方 `Z_5_0150.bin` + 上游补丁数据重建，SHA-256 `2427efaa…`，
    与上游发布清单一致；以 `EG165099.BIN` 命名（字节不变）；
  - 模块：上游 `card/Z5APP.BIN`（`decac246…`，174,244 B）按 MIT 原样转载，
    不声称自建；
  - 上游 `main` 全树快照已合并到 `upstream/wonder-lantern-z5/`（`0aef90d`）；
  - 1.9.x（1.99 固件 + r55 模块，含 NP3 配方）是历史线，资产保留；两条线不混搭。
- 待上游补全接线代码后，可再按 B113 源码树重建并对比 `decac246…`；若能复现，再把
  B113 功能并回自有 1.99 线（届时可恢复 NP3 胶片配方）。
- 研究工具：`tools/bvr_disasm.py`、`tools/bvr_dump_parse.py`、`tools/bvr_struct_dump.py`。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
