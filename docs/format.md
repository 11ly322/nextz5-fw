# 容器与模块格式

本文所有偏移都是**小端无关的字节偏移**；整数均为大端（`>u32`），除非特别说明。

## 1. 文件布局

```
0x00  20   header digest = SHA1(body[0x20:] || K8)   （见 digest.md）
0x14  12   未知（不同版本/机型不同，原样保留）
0x20  ..   body（加密）
```

`body` 内部：

```
0x00  32   32 个 ASCII 空格 0x20
0x20   4   module count            (u32)
0x24   4   directory size = 48 + 32*count (u32)
0x28   8   8 个 0
0x30  32*N 目录：{name[16], offset u32, length u32, 8 个 0}
...        模块首尾相接
end-16 2   包 CRC16（大端）
end-14 14  14 个 0
```

目录里的 `offset` 是 **body 相对偏移**；第 0 个模块通常从 `0x30 + 32*N` 开始。

以 Z 5 1.50 为例：

```
ex1650_013000.bi   0x0000b0  0x080002
_tpt01_0010.bin    0x0800b2  0x00afea
eg1650_015001.bi   0x08b09c  0x210023a
vr1650_010100.bi   0x218b2d6 0x0ccc08
```

## 2. CRC

CRC-16/CCITT-FALSE：poly `0x1021`，init `0`，不反射，xorout `0`。

约定：**存进去的 CRC 要满足 `crc16(data || crc) == 0`**。
反过来，模块校验就是 `crc16(module_bytes) == 0`，包校验是 `crc16(body) == 0`。

因此修改 payload 后：`new = payload + be16(crc16(payload))`。

## 3. 模块

模块 = `payload || be16(crc16(payload))`，payload 长度 = `length - 2`。

模块头部（payload 内）：

```
0x00  ARM 复位分支：20 2f 00 ea  (b +0xbc88)
0x20  "Ver.MM.mm.pp"  12 字节 ASCII
0x34  代码/数据
end   （无 CRC，CRC 在模块末尾 2 字节）
```

相机显示/比较的版本来自**文件名** `EG1650??.BIN` 的 `??`
（如 `EG165050.BIN` → 1.50），模块内 `Ver.` 只是显示与标识，改它不会改变比较结果。

## 4. XOR 掩码

从 body 局部下标 `0x20` 起（即文件 `0x40` 起）加密，对称：

```
plain[i] = cipher[i] ^ T1[i & 0xFF] ^ T2[(i >> 8) & 0xFF] ^ T3[(i >> 16) & 0xFF]
```

- 周期 2^24 = 16 MiB
- `T1/T2/T3` 各 256 字节，见 `masks/z5_xor_tables.json`
- 同一套表对 Z 5 / Z 6 / Z 7II / Z 50 / Z 6II / Z 8 都成立（跨机型、跨版本常量）
- 头部 0x20 字节和 32 个空格是明文

Python 实现见 `tools/z5fw.py::crypt`。

## 5. 构建容器时的限制

头部摘要是 `SHA1(body[0x20:] || K8)`，K8 含 ROM 里的 8 字节种子（见 `digest.md`），
固件内没有。所以**修改过 body 的容器无法重算合法头部**；本仓库的 `build` 只能保持原头，
仅适用于“头部不变、body 也不变”的往返测试。真正可刷写的路径是裸模块（`flashing.md`）。
