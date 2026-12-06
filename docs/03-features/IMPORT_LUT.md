# 导入自定义 LUT（`.cube` → 机内）

> 文档状态：2026-12-06 随 v3.0.0 文档重组迁移；技术内容保持原文，最后核对日期以 git 历史为准。


机内 LUT 只认 **WL3L** 容器，槽位固定 9 个，且只作用于**拍出来的 JPEG 单张**。
本教程用仓库自带的 `tools/lut_wl3l.py` 把常见的 `.cube` 转成机内格式。

> 前置：相机要装带 JPEG 门控的集成固件（1.99，Release 里的 `EG165099.BIN`）和卡模块
> `Z5APP.BIN`。只有固件、没有卡模块时不会有 `LUT设置` 菜单。

## 1. 准备 LUT 文件

| 要求 | 说明 |
| --- | --- |
| 类型 | **3D LUT**（`LUT_3D_SIZE`），1D LUT 不支持 |
| 尺寸 | 常见 33³ / 65³ 都可以，转换时统一重采样到 17³ |
| 输入域 | 应为 `DOMAIN_MIN 0 0 0` / `DOMAIN_MAX 1 1 1`；非标准域的 LUT 效果会偏（见第 7 节） |
| 色彩空间 | 以 **sRGB / Rec.709 全范围**为基准。log 素材的 LUT（S-Log3、V-Log 等）直接套会发灰 |

## 2. 转换成机内格式

```bash
python tools/lut_wl3l.py from-cube --cube my-look.cube --size 17 -o 5.WL3L
```

- `--size 17`：机内只接受 **2 / 3 / 5 / 9 / 17** 这几个尺寸（`size-1` 必须是 2 的幂），
  17³ 是 29,500 字节；
- 33³ / 65³ 的 `.cube` 会自动做**三线性重采样**；
- 不加 `--size` 会保留原尺寸：33³ 是 215,644 字节，**超过相机上限（29,522 字节）会被拒绝**，
  菜单里显示 `!`。

转换后核对：

```bash
python tools/lut_wl3l.py info 5.WL3L
```

应输出：

```text
magic WL3L version 1 size 17
domain min (0, 0, 0) max (65535, 65535, 65535)
payload 29478 bytes, samples 4913
```

## 3. 放到卡上

```text
A:\LUT\1.WL3L
A:\LUT\2.WL3L
...
A:\LUT\9.WL3L
```

- **文件名就是菜单里的槽位号**：`5.WL3L` 对应菜单 `LUT：5`；
- 1–9 可以全部替换成自己的，也可以只放其中几个；
- `A:\LUT\LUT.CFG` 不用手写，相机切换菜单时会自动生成。

## 4. 机内选择

设定菜单 → **`LUT设置`** → 三行子页：

| 行 | 取值 | 说明 |
| --- | --- | --- |
| `LUT` | 关 / 1…9 | 按 OK 循环，立即写 `LUT.CFG` 并重载表 |
| `LUT强度` | 100% / 75% / 50% / 25% | 与原图混合的比例 |
| `LUT算法` | 快速 / 标准 | 快速（参数化，约 5 s/张）/ 标准（逐像素 3D，约 12 s/张） |

- 打开 LUT 后拍照会变慢，属正常；关掉（`LUT：关`）不增加耗时；
- 拍完等存储灯灭再动下一张。

## 5. 和机内柔光叠加（v1.9.2 起）

柔光在 **LUT 之后**执行，顺序是「先调色、再柔光」：

- 设定菜单 → `柔光设置` → 类型（关/白柔/黑柔）+ 强度（弱/中/强）；
- 两者都开时耗时相加：实测 LUT 快速 + 柔光约 **10 s/张**，注意相机约 13 s 的拍摄窗口。

## 6. 验证导入结果

1. 把 `LUT` 切到刚导入的槽位，拍一张普通 JPEG；
2. 再切到 `LUT：关` 拍同一画面，两张对比；
3. 想确认「是不是自己的表」：先用一个夸张的测试表（例如 `identity` 生成的恒等表应几乎无变化，
   或把 R/B 对调的 `swap-rb` 表应明显偏色）：

```bash
python tools/lut_wl3l.py swap-rb --size 17 -o 9.WL3L   # 红蓝互换，肉眼一测即知
python tools/lut_wl3l.py identity --size 17 -o 8.WL3L  # 恒等表，应看不出变化
```

## 7. 常见问题

| 现象 | 原因 / 处理 |
| --- | --- |
| 菜单里 `LUT` 行带 `!` | 表加载失败：检查文件是否 17³（`info` 输出的 size）、大小是否 29,500 B、是否放在 `A:\LUT\` |
| 切了槽位没变化 | 确认 `LUT` 不是「关」、强度不是 25%、拍的是 JPEG 单张 |
| 偏色严重、对比奇怪 | LUT 的输入不是全范围 sRGB/Rec.709（例如 log 输入），或 `DOMAIN_MIN/MAX` 不是 0/1；换标准域的 LUT |
| 高光/暗部出现断层 | 17³ 网格较粗，强 S 曲线会露台阶；改用「快速」算法或换更平滑的 LUT |
| 拍照卡住 | 单张超过相机约 13 s 窗口：改用「快速」算法、降低分辨率或关掉其他叠加功能 |
| EXIF 缩略图与主图不一致 | 预览站点（S3/S4/S5）没有套表时会出现；用带门控的集成固件即可一致 |

## 8. 批量导入示例

```bash
# Windows PowerShell
Get-ChildItem *.cube | ForEach-Object {
    $i = ($_.BaseName -split '-')[0]          # 例：3-velvia.cube -> 3
    python tools/lut_wl3l.py from-cube --cube $_.FullName --size 17 -o ("$i.WL3L")
}
```

## 9. 相关文档

- 机内 LUT 的实现、性能与排错：[LUT.md](LUT.md)
- WL3L 容器字段表：[LUT.md 第 4 节](LUT.md)
- 柔光：[SOFT_FOCUS.md](SOFT_FOCUS.md)
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
