# 贡献指南（CONTRIBUTING）

本仓库是 **工具链 + 发布资产 + 文档**。修改前先读 [AGENTS.md](../../AGENTS.md)。

## 范围与红线

- 不提交：官方固件、`.dec` 解密镜像、密钥/派生 dump、相机内存镜像、`out/`、`build/`、
  `__pycache__`、个人路径；
- `upstream/wonder-lantern-z5/` 是只读快照：不要修改；升级时整体替换并更新
  `upstream/README.md` 与 [../03-features/MAINLINE.md](../03-features/MAINLINE.md)；
- 恢复原厂只能用安装器生成的 `EG165050.BIN`（只含 MAIN），**不得引导用户刷尼康官网整包**；
- 不发布会改动子处理器（EX / 防抖 / 触摸）的刷机方案；
- 涉及刷机的文档必须写清“进度中不要拔电池”；
- 文档用中文；`README.en.md` 为英文镜像，两者内容不得互相矛盾；
- 文件名 ASCII；`docs/` 下大写 + 下划线；发布记录放 `docs/05-releases/RELEASE-x.y.z.md`。

## 代码改动检查

```bash
python -m py_compile tools/*.py
python tools/check_docs_links.py
```

改 `tools/z5fw.py` 或 `masks/` 后，至少用自备官方固件跑一次：

```bash
python tools/verify.py <官方 Z_5_0150.bin>
python tools/decrypt.py <官方 Z_5_0150.bin> -o a.dec
```

本仓库当前**没有**相机/模块构建测试链；相关工作在上游仓库进行，本仓库只保留源码快照与
文档说明。不要声称未实际运行的验证结果。

## 文档改动

- 新增/移动/改名文档：同步 [docs/README.md](../README.md) 与对应子目录 README；
- 内部链接用相对路径；移动后检查全部相对链接（要求 0 失效）；
- 不写本机绝对路径、未实测的耗时/成功率/兼容性；相机结论注明日期与范围；
- 历史文档保留原始事实，只更新导航与链接；不确定内容标“待确认”；
- 版本号、哈希、命令必须来自实际产物或已有文档，不臆造。

## 发布流程

1. 生成并核对资产：模块 `Z5APP.BIN`、固件 `EG165099.BIN`、预设、安装说明、`SHA256SUMS.txt`；
2. 更新根 `README.md` 版本表、新增 `docs/05-releases/RELEASE-x.y.z.md`、同步 `index.html` 版本号；
3. 提交文档 → 打 tag → 上传 Release 资产；
4. Pages 自动重建；确认落地页显示新版本号后再算发布完成。

## 上游快照更新

1. 从上游 `main` 重新导出快照（按 `upstream/README.md` 记录的命令）；
2. 整体替换 `upstream/wonder-lantern-z5/`；
3. 更新 `upstream/README.md` 的 commit/日期与 [../03-features/MAINLINE.md](../03-features/MAINLINE.md)；
4. 确认没有把固件/生成物带进快照。

## 提交前

```bash
git status --short
git diff --stat
git diff --check
```

确保没有实验文件、私有输入、`site/`/`.github/` 等未跟踪目录被误加入（除非明确要求纳入）。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
