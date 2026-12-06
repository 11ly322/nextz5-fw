# Z5 扩展 1.5 发布说明（2026-12-02）

> 历史发布说明：内容保持原文；链接已随文档重组更新，资产以 GitHub Release 为准。


本版本只更新**卡模块**和**卡上配方文件**；固件仍是 1.99，不需要重新刷机。

| 文件 | 内容 |
| --- | --- |
| `Z5APP.BIN` | 卡模块 `fix35`，104,300 B，SHA-256 `843dd24342bd1e282db7fc0f9033551bf8b4c29611411a737a5ee57bdc679512` |
| `EG165099.BIN` | 固件 1.99（与 1.4 相同，34,610,650 B） |
| `NP3/FC01.NP3` | FUJI 400：Neutral 基底 + 自定义曲线 + 饱和度 +0.5 |
| `NP3/FC02.NP3` | PROVIA 100F：Neutral + 中性反差曲线 + 饱和度 +1.0 |
| `NP3/FC03.NP3` | VELVIA 100：Neutral + 强反差曲线 + 饱和度 +2.0 |
| `NP3/FC04.NP3` | ACROS 100：Monochrome + 黑白曲线 |

## 1. FILM 的 Color 改为侧载 NP3 配方

fix33 的 Color 只是把相机切到 Neutral/Standard/Vivid/Monochrome，画面并没有真正的
胶片曲线。fix35 起：

- 配方来自卡上 `\NIKON\CUSTOMPC\*.NP3`，模块在**每次开机第一次进入 FILM 页**时，
  用相机原厂「复制到相机」的同一条执行链自动导入 C-1 起（最多 9 个），
  不需要手动走相机的载入/保存菜单；
- `FILM → Color` 的 1–4 档分别选中 **C-1..C-4**；
- Color 为 Off 时标签会显示导入个数，例如 `Color: Off (4)`，方便确认卡上配方已被读到。

## 2. NP3 文件格式

配方按 C1.50 相机自身「保存到卡」写入器的记录结构生成：`NCP\0` + 定长记录
（版本 `0300`、名称 20 B、基底 u16、对比度/亮度=1 表示自定义曲线、饱和度字段）
+ 578 字节曲线记录 + 4 字节结束标记，总长 `0x342`。生成器源码见仓库 `tools/np3_gen.py`。

## 3. 实机验证

- 1.50 上导入 `FC01–FC04`：相机列表全部接受，C-1..C-4 分别记录为
  `FUJI 400`（Neutral）、`PROVIA 100F`、`VELVIA 100`、`ACROS 100`（Monochrome）；
- 1.99 + fix35：`_DSC5435.NEF` 的优化校准数据为 `FUJI 400` / `NEUTRAL`，固件 1.99，
  说明自动导入和 C-1 切换都实际生效；
- 用户确认 `FILM → Color` 在 C-1..C-4 之间切换正常。

证据与对比图：仓库外的本地记录 `artifacts/work/np3-test/`（`EVIDENCE.md`、`fc-grid.jpg`）。

## 4. 已知限制

1. 自动导入在每次开机第一次进入 FILM 页时运行，会按卡上文件顺序**覆盖 C-1 起的槽**；
   卡上 `CUSTOMPC` 只放想保留的配方，C-5..C-9 不受影响。
2. 1.50/1.99 的 NP3 读取器只保留自定义曲线与全局饱和度；Flexible Color 的分色
   （0x1F）和分区调色（0x20）字段会被忽略。
3. 四条曲线是按观感设计的近似，不是从胶片扫描反推的精确 LUT；FUJI 400 以现有
   `Neutral + 颗粒` 观感为基准，仍可继续按实拍样片微调。
4. 首次进入 FILM 页会多约 1 秒的导入时间；导入失败只会让列表为空，不写 flash。
5. 原有 1.4 限制不变：开着胶片颗粒时高速连拍约 4 张后会等待 1–2 秒；29:59 上限
   未解除；运行期码率切换不可用。

## 5. 许可与署名

卡模块架构、菜单注入、`custom_disp`、VUI 与 `z5mod` SDK 参考并复用了
[WonderLantern/wonder-lantern-z5](https://github.com/WonderLantern/wonder-lantern-z5)
的公开源码与研究结论（B50，`e541fd0`）；NP3 记录结构的研究参考了
[justinthevoid/recipe](https://github.com/justinthevoid/recipe) 的公开格式笔记。
我们的改动是增量的，许可与上游声明见 `ATTRIBUTION.md` 与 `UPSTREAM-NOTICE.md`。
本项目与尼康、WonderLantern 无隶属关系。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
