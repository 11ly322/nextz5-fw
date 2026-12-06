# 04-development：开发与维护

本组面向修改工具链、文档或发布流程的人。

## 文件

| 文档 | 内容 |
| --- | --- |
| [TOOLING.md](TOOLING.md) | 12 个工具的用途、依赖、参数、典型用法、输出与注意事项 |
| [CODE_STRUCTURE.md](CODE_STRUCTURE.md) | 仓库结构、`z5fw` 库与 CLI 的关系、数据文件位置 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 贡献边界、代码改动检查、测试方法、发布流程 |
| [PLAN.md](PLAN.md) | 当前进度、已知问题、下一步候选、风险记录 |
| [WL_B113_SYNC.md](WL_B113_SYNC.md) | WonderLantern B113 同步与源码重建报告（产物哈希、构建链、接线缺失） |

## 最短工作流

```bash
# 语法检查（不需要相机/固件）
python -m py_compile tools/*.py
python tools/check_docs_links.py

# 自备官方 Z_5_0150.bin 后：
python tools/verify.py <官方 Z_5_0150.bin>
python tools/decrypt.py <官方 Z_5_0150.bin> -o Z_5_0150.dec
```

- 改 `tools/z5fw.py` 或 `masks/` 后，至少跑一次 `verify` 与一次 `decrypt` 比对；
- `upstream/wonder-lantern-z5/` 是只读快照，升级时整体替换并同步 `upstream/README.md` 与
  [../03-features/MAINLINE.md](../03-features/MAINLINE.md)；
- 文档改动后跑链接检查，并更新 [../README.md](../README.md) 的表格。

## 阅读顺序

1. [TOOLING.md](TOOLING.md) 了解每个脚本；
2. [CODE_STRUCTURE.md](CODE_STRUCTURE.md) 了解代码与数据边界；
3. [CONTRIBUTING.md](CONTRIBUTING.md) 了解红线、测试与发布；
4. [PLAN.md](PLAN.md) 与 [WL_B113_SYNC.md](WL_B113_SYNC.md) 了解现状与历史。
