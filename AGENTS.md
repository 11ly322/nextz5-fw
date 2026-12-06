# 仓库约定（NextZ5）

给维护者和自动化代理看的规则。改动本仓库前先读一遍。

## 范围

本仓库是 **工具链 + 发布资产 + 文档**：解析官方容器、生成可刷写裸模块、发布 Z5 Extensions
集成包、维护落地页。相机固件本体、解密镜像、密钥、dump 一律不进仓库。

`upstream/` 是上游 **WonderLantern/wonder-lantern-z5** 主线的**只读源码快照**（MIT）：
不要修改其中文件；升级时从上游 `main` 重新导出快照并整体替换，同步更新
`upstream/README.md` 的 commit/日期与 `docs/03-features/MAINLINE.md`。

## 语言与命名

- 文档用中文；`README.en.md` 为英文版，两者不要互相矛盾。
- 文件名 ASCII；`docs/` 下统一 **大写 + 下划线**（`RESTORE_STOCK.md`），发布记录放
  `docs/05-releases/RELEASE-x.y.z.md`。
- 命令、路径、哈希写进代码块，不写本机绝对路径。

## 绝不提交

- 官方固件、`.dec` 解密镜像、密钥/掩码以外的派生 dump、相机内存镜像；
- `*.exe`、`out/`、`build/`、`__pycache__/` 等生成物；
- 个人路径、用户名、群聊截图。

`.gitignore` 已覆盖常见后缀；提交前看 `git status --short`。

## 改动代码时

```bash
python -m py_compile tools/*.py
python tools/verify.py <官方 Z_5_0150.bin>   # 需要自备官方固件
python tools/decrypt.py <官方 Z_5_0150.bin> -o a.dec
```

- 改 `tools/z5fw.py` 或 `masks/` 后，至少跑一次 `verify` 与一次 `decrypt` 比对；
- 文档里不写未实测的耗时、成功率或兼容性；相机验证注明日期与范围。

## 发布流程

1. 生成并核对资产（模块 `Z5APP.BIN`、固件 `EG165099.BIN`、预设、安装说明、`SHA256SUMS.txt`）；
2. 更新 `README.md` 版本表、新增 `docs/05-releases/RELEASE-x.y.z.md`、同步 `index.html` 版本号；
3. 提交文档 → 打 tag → 上传 Release 资产；
4. Pages 会自动重建，确认落地页显示新版本号后再算发布完成。

## 安全红线

- 恢复原厂只能用安装器生成的 `EG165050.BIN`（只含 MAIN），**不要引导用户刷官方整包**；
- 不发布会改动子处理器（EX / 防抖 / 触摸）的刷机方案；
- 涉及刷机的文档必须写清“进度中不要拔电池”。
