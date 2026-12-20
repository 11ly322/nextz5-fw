# 上游主线源码快照（WonderLantern/wonder-lantern-z5）

本目录是 **WonderLantern/wonder-lantern-z5** `main` 分支的完整快照，用作本项目
（NextZ5）的主线源码基线。

| 项 | 值 |
| --- | --- |
| 上游仓库 | <https://github.com/WonderLantern/wonder-lantern-z5> |
| 分支 | `main` |
| commit | `e38833996da38d51d63bd323c6ebbbba562e42af`（2026-12-18） |
| 许可 | MIT（见 `LICENSE`，Copyright (c) 2026 Z5 Extensions contributors） |
| 同步日期 | 2026-12-20 |
| 同步差异 | **C140 大版本**：C125 固件 + C140 模块、Live Photo、像素位移、L84 LUT、新转换器/合成工具等（6 个提交） |

## 内容

上游仓库的完整树：`src/card_module/`（卡上模块源码）、`src/firmware_hooks/`（固件钩子）、
`patch.py` + `patch_data/`（固件补丁数据）、`card/`（上游发布的 `Z5APP.BIN` 与音效）、
`docs/`、`tests/`、`tools/`、`licenses/`。

**不含**尼康固件本体、解密镜像、密钥或相机 dump。

## 使用约定

- 本目录只作**只读基线**：不要在这里直接改代码；本项目自己的工具在 `tools/`，文档在
  `docs/`，发布资产在 Release。
- 二次开发请复制到工作目录或 fork 后修改，并保留上游 MIT 声明。
- 升级方式：在本地克隆上游后执行

  ```sh
  git archive --format=tar origin/main -o wl-main.tar
  # 解包并整体替换 upstream/wonder-lantern-z5/
  ```

  然后更新上表的 commit 与日期，并在 `docs/03-features/MAINLINE.md` 记录版本变化。

## 与发布资产的关系

v4.0.0 起主线采用上游 **C140**：C125 固件（本地重建，`a425a4f3…`，以 `EG165099.BIN` 分发）
与 C140 卡模块（上游 MIT 二进制，276,884 B，`5b48b7f9…`）。C140 源码完整，可按
`docs/CARD_MODULE_BUILD.md` 重建；本项目的 NP3 自动导入/黄金构图未合入 C140（保留在 v3.0.0）。
旧 B113 快照说明见 [../docs/04-development/WL_B113_SYNC.md](../docs/04-development/WL_B113_SYNC.md)。
