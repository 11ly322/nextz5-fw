# Z5 扩展 1.6 发布说明（2026-12-02）

> 历史发布说明：内容保持原文；链接已随文档重组更新，资产以 GitHub Release 为准。


本版本只更新**卡模块**；固件仍是 1.99，不需要重新刷机。

| 文件 | 内容 |
| --- | --- |
| `Z5APP.BIN` | 卡模块 `fix52`，103,592 B，SHA-256 `f6cc4088155052328247d6343314324eccb882b9a86d934f4008087867e0f551` |
| `EG165099.BIN` | 固件 1.99（与 1.5 相同，34,610,650 B） |
| `NP3/FC01.NP3` | FUJI 400：Neutral 基底 + 自定义曲线 + 饱和度 +0.5 |
| `NP3/FC02.NP3` | PROVIA 100F：Neutral + 中性反差曲线 + 饱和度 +1.0 |
| `NP3/FC03.NP3` | VELVIA 100：Neutral + 强反差曲线 + 饱和度 +2.0 |
| `NP3/FC04.NP3` | ACROS 100：Monochrome + 黑白曲线 |

## 1. 颗粒恢复为 WonderLantern Z5 原版

1.5 之后的颗粒实验（大团块、普通 C 内核、强制 step、Grain Standard/Fine）全部移除，
`jpeg_a42.inc`、`jpeg_a43.inc`、`jpeg_a44.inc`、`a48_crd.inc` 按
[WonderLantern/wonder-lantern-z5](https://github.com/WonderLantern/wonder-lantern-z5)
（B50，`e541fd0`）的原版实现还原：256×256 颗粒场、7 抽头滤波、A50 内核、NEF `crd:` 颗粒写入。

`FILM` 页因此回到上游的 6 行：

1. 关闭
2. FUJI400
3. HP5
4. 强度（1–6）
5. NEF write：On/Off
6. **Color**（我们保留的胶片色彩）

上游没有 Grain Standard/Fine 功能，所以这一行不再存在。

## 2. 保留胶片色彩侧载

- 首次进入 FILM 页时，模块用相机原厂「复制到相机」执行链，把卡上
  `\NIKON\CUSTOMPC\*.NP3` 自动导入 C-1 起（最多 9 个）；
- `FILM → Color` 的 1–4 档映射到 C-1..C-4；Off 标签显示导入个数（如 `Color: Off (4)`）；
- NP3 为自生成的经典容器（0x342，含 578 字节曲线）；1.50/1.99 只保留曲线与全局饱和度。

## 3. 验证范围

- 模块构建通过（3 image、0 violation，custom_disp 12,492 B < 16 KiB）；
- 颗粒实现来自上游 WonderLantern Z5（其 A52 记录为作者实机测试通过）；
- 胶片色彩导入/切换沿用 1.5 的实机结论（FC01–FC04 导入 C-1..C-4、EXIF 配方名保留）；
- 本版 6 行菜单与颗粒观感待用户实机确认（`camera_verified: false`）。

## 4. 已知限制

1. `FILM` 页为 6 行，没有 Grain Standard/Fine；这是上游颗粒实现的边界。
2. 颗粒加在 JPG 与 NEF 内嵌预览上；开着颗粒时高速连拍约 4 张后会等待 1–2 秒（上游已知行为）。
3. Color 需要卡上 `CUSTOMPC` 里有 NP3；首次进 FILM 会自动覆盖 C-1 起的槽。
4. 1.50/1.99 的 NP3 读取器只保留曲线与全局饱和度，分色/分区调色字段会被忽略。
5. 29:59 录制上限未解除；运行期码率切换不可用。

## 5. 许可与署名

颗粒与卡模块架构参考并复用了 WonderLantern/wonder-lantern-z5 的公开源码（B50，`e541fd0`）；
NP3 记录结构参考了 justinthevoid/recipe 的公开格式笔记。我们的改动（胶片色彩导入与
Color 映射）是增量的，见 `ATTRIBUTION.md` 与 `UPSTREAM-NOTICE.md`。
本项目与尼康、WonderLantern 无隶属关系。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
