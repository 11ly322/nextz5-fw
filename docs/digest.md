# 头部摘要链与 EXPEED 6 KDF

## 1. 摘要链（Z 5 eg，模块内偏移）

入口 `eg+0x1b6e10`（运行地址 `0x101b6e10`，基址 `0x10020000`）：

```
r0 = *0xc18c680c           ; 全局上下文 ctx
r4 = [r0+0x28]             ; length
r2 = length - 0x20
r0 = body + 0x20
...
set_cb(0x101d6e0d)         ; 0x1bdd7c 写 ctx->cb
set_buf(body+0x20, len-0x20)  ; 0x1bdd82 写 ctx->buf/len
copy_hdr(hdr, 0x14)        ; 0x1bdd8a 复制头部期望摘要到 ctx+0x20
inject_k8(0x10000088, 0x448, buf) ; 0x1bdd96
digest_entry()             ; 0x1beeda
```

`inject_k8`（`eg+0x1bdd96`）先把 `0x10000088` 的 8 字节复制到 `ctx+0xC`，
把 `0x448` 存到 `ctx+0x14`，再跳 `0x1021bfd0`（strcpy，把模型名拷到 `ctx+0x18`）。

`digest_entry`（`eg+0x1beeda`）：

```
r7 = ctx->cb
state = rev(~0x448) = 0xB7FBFFFF
ctx->state = state
cb(ctx+0xC, 8, state)          ; 生成 K8
memcpy(body+len, K8, 8)
len += 8
sha1_init(); sha1_update(ctx->buf, ctx->len); sha1_final()
memcmp(ctx->hdr, digest, 0x14)
```

所以：

```
header[0x00:0x14] == SHA1( body[0x20:] || K8 )
```

（`body[0x20:]` 是 body 去掉 32 个空格之后的部分。）

## 2. KDF（`eg+0x1bdca8`，即 `0x101d6e0d - 0x10020000`）

两个 256 字节表 `T`、`U`（Z 5：`T=eg+0x1ce10e4`、`U=eg+0x1ce11e4`，四个 E6 机型逐字节相同）：

```
x = fold(state)                 ; 四个字节异或
b = T[x]
acc = 0
for c in name:                  ; "Z_5"
    d = toupper(c)
    acc = acc*10 + (d - '0' if d != ' ' else ...)
a = U[acc]
cur = b
step = a * 0x260
for i in range(8):
    cur = (cur + step) & 0xFF
    step = (step + a) & 0xFF
    dst[i] ^= cur
```

即 `k[i] = b + a*((i+1)*0x260 + i*(i+1)/2) (mod 256)`。

Z 5 实测：`acc("Z_5")=55`，`U[55]=0xa3`，`state=0xB7FBFFFF → x=0x4C`，`T[0x4C]=0x47`，
keystream = `672a90994594861b`。

其他 E6 机型（同表）：

| 机型 | acc | a | b |
| --- | --- | --- | --- |
| Z 5 | 55 | 0xa3 | 0x47 |
| Z 6 | 56 | 0x6b | 0x47 |
| Z 7II | 57 | 0x47 | 0x47 |
| Z 50 | — | — | 0x47 |

独立佐证：`acc("Z_8")=58 → U[58]=0x7f`，与社区 E7 求解器对 Z 8 得出的 `a=0x7f` 一致。

## 3. K8 与 ROM 种子

```
K8 = ROM[0x10000088 : 0x10000090] XOR keystream
```

- `0x10000088` 位于模块加载区 `0x10020000` 之下，属于平台 ROM/SRAM
- 对 Z 5 镜像做了 1 字节步进的全偏移扫描：任何连续 8 字节窗口 XOR keystream 后再算 SHA1
  都不匹配头部 ⇒ 种子的明文不在固件里
- 结论：**静态无法为修改过的容器签发头部**；这也是为什么采用裸模块路径

## 4. 加载基址

`0x10020000`（不是 `0x10000000`）。判据：

- 以该基址把字面量里的奇地址当 Thumb 函数入口，38% 落在函数序言（`push`），
  换 `0x10000000` 只有 0.6%（随机水平）
- `0x1b6c20 ldr.w r8,[pc,#0x1a0]` 取 `0xc18c6860` 再 `sub #0x54` 得 `0xc18c680c`，
  与 verify 用的 `ctx` 完全一致

由此回调 `0x101d6e0d` 实际是 `eg+0x1b6e0c` 的一条 `b.w 0x1bdca8` 跳板。
