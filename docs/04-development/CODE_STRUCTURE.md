# 仓库结构（CODE_STRUCTURE）

## 顶层

| 路径 | 作用 |
| --- | --- |
| `README.md` / `README.en.md` | 项目门户（中文 / 英文） |
| `LICENSE` | 本项目 MIT 许可 |
| `NOTICE.md` | 商标、风险、第三方声明与免责声明 |
| `AGENTS.md` | 仓库约定（维护者/自动化代理） |
| `index.html` | GitHub Pages 落地页 |
| `docs/` | 全部文档，入口 [docs/README.md](README.md) |
| `tools/` | 容器/模块/LUT/NP3/研究脚本（见 [TOOLING.md](TOOLING.md)） |
| `masks/` | 从固件恢复的 XOR 掩码表 |
| `presets/lut/` | 九个机内 LUT 预设（`.WL3L`） |
| `presets/np3/` | 四份 NP3 胶片配方 |
| `licenses/` | 第三方许可证原文（Noto CJK OFL） |
| `upstream/wonder-lantern-z5/` | 上游主线源码**只读快照**（MIT） |
| `site/`、`.github/` | 本地静态站与 Pages workflow；当前未纳入 git（待确认） |

## tools/ 的分层

```text
z5fw.py                容器库：CRC16 / XOR / 解析 / 校验 / 加解密
   ├─ z5fw_cli.py      decrypt / verify 的共用 CLI 实现（无 __main__）
   │    ├─ decrypt.py  官方容器 → 头部 + 明文 body
   │    └─ verify.py   只读校验
   ├─ mkmodule.py      .bi 载荷 → EG1650??.BIN（版本/补丁/CRC）
   ├─ mkrollback.py    MAIN → 只含 MAIN 的裸模块
   ├─ lut_wl3l.py      WL3L 容器（identity/swap-rb/invert/from-cube/info）
   ├─ lut_presets.py   九个预设生成器（依赖 lut_wl3l）
   └─ np3_gen.py       NP3 配方生成/查看

独立研究工具（固定地址假设，换固件可能失效）：
bvr_disasm.py       MAIN 区间反汇编（需 capstone）
bvr_dump_parse.py   B5 RAM dump 的 BVR 结构
bvr_struct_dump.py  BVR 传输对象/请求结构
```

## 数据与外部依赖

| 数据 | 说明 |
| --- | --- |
| `masks/z5_xor_tables.json` | T1/T2/T3 各 256 B，XOR 周期 16 MiB；`decrypt/verify` 默认读取 |
| `presets/lut/1..9.WL3L` | 17³ 3D LUT，文件结构见 [../03-features/LUT.md](../03-features/LUT.md) |
| `presets/np3/FC01..FC04.NP3` | NP3 配方，见 [../../presets/np3/README.md](../../presets/np3/README.md) |
| `upstream/wonder-lantern-z5/` | 上游源码快照；升级方式见 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [../03-features/MAINLINE.md](../03-features/MAINLINE.md) |

## 文档结构

`docs/` 按主题分七组：格式、刷机、功能、开发、发布、研究、法务。导航见
[../docs/README.md](README.md)。移动/新增文档时必须同步该表。

## 命名与边界

- 文档文件名：ASCII、大写 + 下划线；发布记录固定 `docs/05-releases/RELEASE-x.y.z.md`；
- 不放入：官方固件、`.dec` 镜像、密钥、相机内存镜像、`out/`、`build/`、`__pycache__`；
- `upstream/` 只读，不要在其中改动；
- 卡模块构建链与 SDK 不在本仓库内；需要构建模块时按上游仓库文档进行（见
  [../03-features/MAINLINE.md](../03-features/MAINLINE.md)）。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
