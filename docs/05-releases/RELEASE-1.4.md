# Z5 扩展 1.4 发布说明（2026-12-01）

> 历史发布说明：内容保持原文；链接已随文档重组更新，资产以 GitHub Release 为准。


本版本**只更新卡模块**；固件仍是 1.99，不重新刷机。

| 文件 | 内容 |
| --- | --- |
| `Z5APP.BIN` | 卡模块 `fix33`，103,984 B，SHA-256 `8335469d19fe5b1d08acda6c6d9134352600fce949654dd132ece9c56d7aaa9f` |
| `EG165099.BIN` | 固件 1.99（与 1.3 相同，34,610,650 B） |

## 1. 卡模块 fix33 改了什么

### 1.1 FILM 页：7 行，删除 Options 子页

`扩展功能 → FILM` 现在是 7 行：

1. 关闭
2. FUJI400
3. HP5
4. 强度（进入后 1–6）
5. **NEF write：On/Off**
6. **Grain：Standard/Fine**
7. **Color：Off/Fuji400/Provia/Velvia/Acros**

原来的 `Options` 子页（同页索引换页头）已删除；NEF 写入与 Grain 质感直接按 OK 切换，
这也移除了 Options 页偶发死机的路径。

### 1.2 质感 Standard/Fine 写进 NEF 的 `crd:` 颗粒

以前 Fine/Standard 只影响相机直出 JPEG 与 NEF 内嵌预览；Lightroom 读的是 NEF 自带
`crd:` 参数，看不出差别。fix33 起质感也写进 XMP：

| 设置（FUJI400、强度 3） | GrainAmount | GrainSize | GrainFrequency |
| --- | --- | --- | --- |
| Standard | 32 | 40 | 65 |
| Fine | 26 | 34 | 65 |

HP5 强度 3：Standard 28/33，Fine 22/28。相机内 JPEG 的 Fine 仍是原振幅的 0.55 倍。

**实机核对**：`_DSC5407.NEF`（Standard）= 32/40/65，`_DSC5408.NEF`（Fine）= 26/34/65。

### 1.3 文字槽重号修复（偶发乱码根因）

原 Overlays 入口行/页面标题使用 283–287、289，与「照片画幅」页的 283–286、FILM 的
288/290 重号，谁后写谁的文字，表现为「扩展功能 / 连拍提速 / Overlays 概率乱码」。
fix33 把 Overlays 移到 **294–299**（入口 294、Golden 297、Diagonal 298、标题 299）。

## 2. 验证范围

实机确认：

- FILM 页 7 行显示、NEF write 与 Grain 切换；
- 质感 Standard/Fine 对应 NEF `crd:` 数值（5407/5408 如上）；
- 菜单反复进出与设置持久（用户确认）。

未覆盖：

- 极长时间菜单压力测试；本机无主机 C 编译器，`tests/card_module` 宿主回归未运行；
- d8/Overlays 的像素行为沿用 fix25 结论，本版未改动绘制代码。

## 3. 已知限制

1. A（解除 29:59）仍未实现；1.99 已恢复录制正常。
2. 开着胶片颗粒时高速连拍会在约 4 张后等待 1–2 秒；需要高速连拍请把 FILM 设为关闭。
3. 连拍提速每次开机默认关；开着它时需手动关原厂「连拍时查看全部」。
4. C/D 线条只在自定义 DISP 页，普通拍摄主屏不画。
5. 运行期码率（B）不可用，菜单入口已删。

## 4. 许可与署名

卡模块架构、`custom_disp`、菜单注入、d8 网格扩页、VUI 与 `z5mod` SDK 参考并复用了
[WonderLantern/wonder-lantern-z5](https://github.com/WonderLantern/wonder-lantern-z5)
的公开源码与研究结论（B50，`e541fd0`）。我们的改动是增量的，许可与上游声明见
`ATTRIBUTION.md` 与 `UPSTREAM-NOTICE.md`。本项目与尼康、WonderLantern 无隶属关系。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
