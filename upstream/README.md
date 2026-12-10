# 上游主线源码快照（WonderLantern/wonder-lantern-z5）

本目录是 **WonderLantern/wonder-lantern-z5** `main` 分支的完整快照，用作本项目
（NextZ5）的主线源码基线。

| 项 | 值 |
| --- | --- |
| 上游仓库 | <https://github.com/WonderLantern/wonder-lantern-z5> |
| 分支 | `main` |
| commit | `24a778a84a44ba409c98dcbfddbbd9e73ae296be`（2026-12-07） |
| 许可 | MIT（见 `LICENSE`，Copyright (c) 2026 Z5 Extensions contributors） |
| 同步日期 | 2026-12-07 |
| 同步差异 | 3 个上游文档提交：B108 固件必刷提示、B85 码率说明 |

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

主线发布使用 B108 固件（本地重建，`2427efaa…`）与 B113 卡模块（上游发布的二进制，
`decac246…`）。上游源码缺少该模块的接线代码，无法按源码重建；详见
[../docs/04-development/WL_B113_SYNC.md](../docs/04-development/WL_B113_SYNC.md)。
