# 01-format：格式与原理

本组解释“固件文件是什么、校验怎么算、为什么只能走裸模块”。只读研究，不涉及改机操作。

## 文件

| 文档 | 内容 |
| --- | --- |
| [FORMAT.md](FORMAT.md) | 外层容器布局、body 布局、目录项、模块结构、CRC16、XOR 掩码、重打包与往返验证 |
| [DIGEST.md](DIGEST.md) | 头部摘要链、EXPEED 6 KDF、K8 与 ROM 种子、加载基址 `0x10020000` |
| [PATCHES.md](PATCHES.md) | 常用补丁位（模块内偏移）：verify、长曝光、录制上限、码率表、视频模式表、代码空洞 |

## 数据流（文字版）

```text
官方升级包 Z_5_0150.bin
  └─ 外层：[0x00:0x14] SHA1 头部摘要 + [0x14:0x20] 12 B 未知 + body（XOR 掩码）
       └─ body：[0x00:0x20] 32 个 ASCII 空格（明文哨兵）
            → [0x20] 模块数 / [0x24] 目录长度
            → 目录项 N × {名字, offset, length, 8 个 0}
            → 模块首尾相接，每个模块尾 2 B CRC16
            → end-16：2 B 包 CRC + 14 个 0
  └─ 头部摘要校验：verify → digest_entry → KDF（ROM 种子）→ SHA1(body[0x20:] || K8)
       └─ 种子不在固件内 ⇒ 修改后的 body 无法重签 ⇒ 容器不可直接刷
  └─ 可行通道：裸模块 EG1650??.BIN（相机只校验模块 CRC）
       └─ 模块内偏移补丁（PATCHES.md） + 末尾 4096 B 代码空洞
```

## 阅读顺序

1. [FORMAT.md](FORMAT.md)：先弄清容器与模块的边界；
2. [DIGEST.md](DIGEST.md)：再理解为什么改容器不可行；
3. [PATCHES.md](PATCHES.md)：最后看可用的补丁位与自检清单。

## 注意

- 地址/偏移/哈希均以文档原文为准；补丁偏移是**模块内偏移**，不是文件偏移或运行地址；
- 本组只做静态格式说明，不构成刷机步骤；刷机安全见 [../02-flashing/README.md](../02-flashing/README.md)。
