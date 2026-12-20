# 把 NP3 自动导入与构图辅助移植到 C140

> 状态：2026-12-20 完成源码移植与本地构建（v4.1.0 预发布）；**未实机验证**。
> 补丁：`tools/c140_port/nextz5-c140-port.patch`。

## 范围

在 v4.0.0（上游 C140）基础上恢复本项目两项自有能力：

1. **NP3 自动导入**（原 B113 / p3k 行为）：图像效果 → 胶片颗粒页新增第 6 行 `Color`；首次进入时扫描
   `NIKON\CUSTOMPC\FC01–04.NP3`，经原厂“复制到相机”链导入 C-1…C-4；
2. **黄金比例 / 对角线构图**：显示功能 → 构图辅助 → 两行开关，叠加在自定义 DISP 的 LCD/EVF 尾部绘制。

不改上游固件补丁，不生成/刷写固件；C140 模块要求配合 C125 固件使用。

## 与 C140 现有资源的分配

| 用途 | 槽 | ID | 备注 |
| --- | --- | --- | --- |
| NP3 Color 行 | 301 | `0x2F85` | C140 已用 288 / `0x2FFA` 等，不能沿用旧值 |
| 构图入口行 | 302 | `0x2F86` | 显示功能页新增第 5 行 |
| 构图标题 | 303 | — | 标题文本槽 |
| 黄金比例行 | 304 | `0x2F87` | |
| 对角线行 | 302 | `0x2F88` | 与入口共用文本槽（返回时 b51_open 重写入口标签） |

- NP3 日志索引：15 / 16 / 17 / 21；构图页头指针：索引 18（C140 仅用 8/9/11/13/14，均不冲突）；
- 构图持久化：MENU.DAT word 4 bit 16（黄金）/ bit 17（对角线），掩码 `0x00030000`；避开
  `custom_control`（0–10）与 C140 画幅位（12–15）；
- 菜单挂点：`b51_menu_install.inc` 的 `display[]` 与 `b51_open`；构图页 2 行，返回 `b51_display`；
- 覆写绘制：`custom_disp/overlay_render.h` 两处 `aspect_mask_paint` 后调用 `guides_paint`；
  C140 的 overlay 预算已是 16384，无需改 `display.c`；
- 上游 `build.py` 在中文路径下生成的 `layout.c` 使用绝对 include 会失败，补丁把该 include 改为相对
  `"main.c"`（仅构建兼容，不影响产物逻辑）。

## 复现构建

前提：上游快照（`upstream/wonder-lantern-z5`，`e388339`）、`work/re/group108/out/EG165050.BIN`
（第 108 组 MAIN，`6389847f…`）、本机 `arm-none-eabi-gcc`、Python 3.10+（capstone 5.0.7）、可写临时目录。

```sh
# 1) 准备 C140 源码副本（必须同时带 patch_data，build.py 会读取）
cp -r upstream/wonder-lantern-z5/src  work/re/c140-work/src
cp -r upstream/wonder-lantern-z5/patch_data work/re/c140-work/patch_data

# 2) 应用移植补丁（在含 src/ 的目录执行，即 work/re/c140-work）
git apply /path/to/nextz5-c140-port.patch

# 3) 构建（Z5_EXTRA 取自上游 docs/CARD_MODULE_BUILD.md 的 C140 列表）
export Z5_EXTRA="-DB2_LVSZ -DJPEG_LOG -DBURST_EXTRA_BITS=0x60u -DJPEG_A42 -DJPEG_A43=1 -DJPEG_A44 -DJPEG_A45 -DSETUP_SAVE_REOPEN -DLIGHTROOM_GRAIN -DA48_CRD -DJPEG_A50 -DBURST_BOOT_OFF -DA51_KERNEL2 -DFONT_EXT -DASPECT43_FX -DA83_TRACE -DA84_FW -DA43_MASK_COLOR=0xB3000000u -DB1_LVWIN -DBAT_FONT2 -DLOAD_CLIP_FIX -DASYNC_CLIP_LOAD -DB50_WAKE_USER -DB50_DATE_STAMP -DB51_GROUP_MENU -DB82_HOLD -DSKIN_F1 -DSKIN_F2 -DSKIN_F5 -DSKIN_F7 -DIMAGE_FX_MENU -DLUT3D -DLUT_YIELD -DLUT_POPUP -DLUT_THUMBS -DIMENU_P2 -DIMENU_B101 -DIMENU_EXT -DLUT_LV -DSOFT_FOCUS -DIMENU_LUT2 -DLV_MIST -DLV_PCKICK -DLV_PCKICK_FAST -DB22_SYSMAP -DB23_PERIPH -DC12_CLKSCAN -DPXS_CAPTURE -DLIVE_PHOTO"
python -B src/card_module/build.py --sdk src/z5mod-sdk \
  --firmware /path/to/group108/EG165050.BIN \
  -o build/c140-port/Z5APP.BIN
```

本次产物：**269,144 B**，SHA-256 `9e53eba2142d32b26a88f2ad7f239218b0b917cca6ec1883c6b309f943c67329`；
未加 `--legacy-firmware`，是**当前固件单兼容**构建，故与上游双兼容发布版（276,884 B / `5b48b7f9…`）不同。
构建报告确认 `release_firmware_sha256 = a425a4f3…`（C125）。

## 验证与限制

- 已完成：本机交叉编译、构建器 ABI/布局/镜像/保留段检查、`git apply --check` 可复现；
- 未完成/未验证：实机 NP3 导入与构图 overlay；上游 `tests/card_module/` 宿主测试在 Windows 下缺 `cc`
  且部分脚本按系统编码读取，未作为门槛；
- 需要重点实机确认：胶片颗粒页 Color 行显示/循环、C-1…C-4 是否写入、构图两开关是否持久化、
  LCD/EVF 是否绘制、与 C140 L84/柔光/实况同开时是否冲突。
