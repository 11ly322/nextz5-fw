# 头部摘要链与 EXPEED 6 KDF

> 文档状态：2026-12-06 随 v3.0.0 文档重组迁移；技术内容保持原文，最后核对日期以 git 历史为准。


本文说明 Z 5 固件如何校验整包容器：`verify → digest_entry → KDF → SHA-1` 的完整调用链、
密钥 `K8` 的推导方式、为什么静态拿不到种子，以及模块加载基址的判定证据。

- 所有地址均为**模块内偏移**（相对 `eg1650_015001.bi` 的 payload）。
- 运行地址 = `模块基址 0x10020000 + 偏移`。
- 数据来自对官方 1.50 的静态分析，并用 1.40 旧版样本交叉核对（函数逐指令相同）。

---

## 1. 调用链总览

```
eg+0x2102ec   bl  0x1b6e10        ; upgrade_main → verify()
eg+0x1b6e10   verify:
                ldr r0,=0xc18c680c       ; 全局上下文 ctx
                ldr r4,[r0+0x28]         ; body 长度
                set_cb(0x101d6e0d)       ; 回调 = 跳板 eg+0x1b6e0c → b.w 0x1bdca8
                set_buf(body+0x20, len-0x20)
                memcpy(ctx+0x20, header, 0x14)   ; 期望摘要
                memcpy(ctx+0x18, "Z_5", 3)       ; 机型名
                inject_k8(0x10000088, 0x448, buf) ; ROM 种子 + 状态
                bl digest_entry(0x1beeda)
                ; 返回 0 = 通过
```

两条升级路径由 `eg+0x1b81f4` 选路函数决定：

```
0x1b81f4:  ldr r0,=0xc18c680c
           ldrb r1,[r0]
           cmp r1,#4
           beq 0x1b8200
           movs r0,#0 ; bx lr
0x1b8200:  ldr r0,[r0,#0x2c] ; bx lr
```

调用方 `0x2102e2` 根据返回值选择：

| 条件 | 路径 | 用途 |
| --- | --- | --- |
| `ctx->byte0 == 4` 且 `ctx+0x2c != 0` | `0x2102ec bl verify` | 整包容器：做 SHA-1 摘要校验 |
| 其它（默认） | `0x2102fa bl 0x1b6c1c` | 裸模块：回读比对 + 按类型分派，**不做摘要** |

`ctx->byte0` 在模块内没有任何写入点，由运行时/引导设置；因此不能靠构造文件切到另一条路径。

---

## 2. `verify`（`eg+0x1b6e10`）

- 运行地址 `0x101b6e10`；函数序言字节 `f0 b5 06 46 fe 48 8f b0`
  （`push {r4,r5,r6,r7,lr}; mov r6,r0; ldr r0,[pc,#0x3f8]; sub sp,#0x3c`）。
- 全镜像中该序言**唯一**，`bl` 调用者也只有一个（`0x2102ec`），便于打补丁且不会误伤。
- 回调 `0x101d6e0d` 是奇数（Thumb），指向 `eg+0x1b6e0c` 的跳板：
  `b.w 0x1bdca8`，即真正的 KDF 入口。

## 3. `digest_entry`（`eg+0x1beeda`）

```
r7  = ctx->cb                    ; = 0x101d6e0d
state = rev(~0x448)              ; = 0xB7FBFFFF
ctx->state = state
cb(ctx+0xC, 8, state)            ; KDF 生成 8 字节 K8
memcpy(body + len, K8, 8)        ; 追加到 body 之后
len += 8
sha1_init(); sha1_update(ctx->buf, ctx->len); sha1_final()
memcmp(ctx->hdr, digest, 0x14)   ; 与头部 20 字节比较
```

所以恒等式为：

```
header[0x00:0x14] == SHA1( body[0x20:] || K8 )
```

注意 `body[0x20:]` 是**去掉 32 个空格之后**的部分；`len` 也是去掉空格后的长度。

---

## 4. KDF（`eg+0x1bdca8`）

两张 256 字节表：`T = eg+0x1ce10e4`、`U = eg+0x1ce11e4`
（Z 5 偏移；四个 E6 机型逐字节相同）。

伪代码：

```
x    = fold(state)                      # 四个字节异或
b    = T[x & 0xFF]
acc  = 0
for c in name:                          # 机型名，如 "Z_5"
    d = toupper(c)
    acc = acc * 10 + digit(d)           # 数字取 c-0x30；其它字符按 c%10
a    = U[acc & 0xFF]

step = a * 0x260
cur  = b
for i in range(8):
    cur  = (cur + step) & 0xFF
    step = (step + a)   & 0xFF
    dst[i] ^= cur
```

闭式：

```
k[i] = b + a * ((i+1)*0x260 + i*(i+1)/2)   (mod 256)
```

Z 5 实测：

| 量 | 值 |
| --- | --- |
| `state` | `0xB7FBFFFF` |
| `x = fold(state)` | `0x4C` |
| `b = T[0x4C]` | `0x47` |
| `acc("Z_5")` | `55` |
| `a = U[55]` | `0xA3` |
| keystream | `672a90994594861b` |

四机型参数（同表）：

| 机型 | acc | a | b |
| --- | --- | --- | --- |
| Z 5 | 55 | `0xa3` | `0x47` |
| Z 6 | 56 | `0x6b` | `0x47` |
| Z 7II | 57 | `0x47` | `0x47` |
| Z 50 | — | — | `0x47` |

独立佐证：`acc("Z_8") = 58 → U[58] = 0x7f`，与社区 E7 求解器对 Z 8 得出的 `a = 0x7f` 一致；
Z 8 镜像内不含这段 KDF（E7 用另一套实现）。

---

## 5. K8 与 ROM 种子

```
K8 = ROM[0x10000088 : 0x10000090] XOR keystream
```

- `0x10000088` 位于模块加载区 `0x10020000` **之下**，属平台 ROM/引导区，不在升级包内。
- 对 Z 5 镜像做了 1 字节步进的全偏移扫描：任何连续 8 字节窗口 XOR keystream 后再算
  `SHA1(body[0x20:] || 窗口)` 都不匹配头部（3600 万窗口零命中）。
- 4 种机型名（`Z_5`/`Z5`/`Z 5`/`z_5`）× 全部窗口、以及 13 个结构化候选也全部零命中。
- **结论**：静态无法为修改过的容器签发头部；这是改用裸模块路径的根本原因。
- 若能在真机调试口执行 `memdump 10000088 8`，即可补上这 8 字节，从而签发任意容器。

---

## 6. 模块加载基址 `0x10020000`

证据一：把字面量中的奇地址当 Thumb 函数入口，统计落在函数序言（`push`）的比例：

| 假设基址 | 落在函数序言的比例 |
| --- | --- |
| `0x10020000` | **38.0%** |
| `0x10000000` | 0.6%（随机基线） |

证据二：无摘要路径 `0x1b6c1c` 里 `ldr.w r8,[pc,#0x1a0]` 取池项 `0xc18c6860`，
再 `sub.w r8,r8,#0x54` 得 `0xc18c680c`，与 `verify` 里 `ldr r0,=0xc18c680c` 是同一个全局结构。
两条互不相关的代码路径指向同一地址，只有在 `0x10020000` 基址下才成立。

由此，回调 `0x101d6e0d` 实际是 `eg+0x1b6e0c` 的 `b.w 0x1bdca8` 跳板。

---

## 7. 复现与验证

```bash
# 1) 解密官方包
python tools/decrypt.py Z_5_0150.bin -o Z_5_0150.dec

# 2) 校验结构
python tools/verify.py Z_5_0150.bin

# 3) 定位 verify 序言（需自行反汇编，本仓库不附带固件）
#    eg+0x1b6e10 应为 f0 b5 06 46 fe 48 8f b0
```

手工核对摘要（有 K8 时）：

```python
import hashlib, struct
body = open('Z_5_0150.dec','rb').read()[0x20:]
k8 = bytes.fromhex('PUT_K8_HERE')
print(hashlib.sha1(body[0x20:] + k8).hexdigest())   # 应等于头部 20 字节
```

---

## 8. 未解与注意

- **K8 种子**：8 字节在 ROM，静态不可得（见 §5）。
- **头部 12 字节**（`0x14:0x20`）：不参与校验，语义未知。
- **`ctx->byte0`**：决定选路，写入点不在模块内，无法由文件内容控制。
- 1.40 与 1.50 的 `verify` 逐指令相同（仅地址不同），不存在“旧版弱校验”可借道。
- 本文只描述校验机制，不提供任何绕过签名的方法；实际刷写请走裸模块通道并自担风险。
---

<!-- doc-footer -->
[← 返回文档中心](../README.md) · [文档索引](../README.md)
