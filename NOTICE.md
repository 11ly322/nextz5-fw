# NOTICE

NextZ5 是独立研究项目，与尼康公司（Nikon Corporation）无关，未获其授权、认可或支持。
Nikon、EXPEED 等名称是其各自权利人的商标。

## 固件与数据

- 本仓库**不包含** Nikon 固件、解密镜像、相机 dump 或修改后的可刷写文件。
- `masks/z5_xor_tables.json` 是**从固件中恢复的 XOR 掩码常量**（T1/T2/T3 各 256 字节），
  不是厂商私钥，也不足以单独重建固件。它用于让用户对自己合法取得的官方固件做解密与校验。
- `docs/patches.md` 中的十六进制片段最长 8 字节，仅用于说明补丁的位置与效果。
- 固件版权归尼康所有；请只在你拥有的设备上、按当地法律使用本工具。

## 使用风险

修改或刷入固件可能导致设备损坏、数据丢失与保修失效。风险由操作者承担。

## 第三方来源

- **Z5 Extensions**（<https://github.com/WonderLantern/wonder-lantern-z5>，MIT，Z5 Extensions
  contributors）：固件钩子数据、卡上模块 `Z5APP.BIN` 与默认快门音效。上游要求不要分发其生成的
  `EG165050.BIN`；本项目发布的是用其公开补丁数据在本机独立重建的合并件，来源与差异见
  `docs/extensions.md`。
- **z5mod**（<https://github.com/youyli03/z5mod>，MIT，z5mod contributors）：模块加载器、
  卡上模块使用的 SDK 与构建期解码器。
- **Noto Sans / Noto Sans CJK SC**（The Noto Project Authors / Adobe-Google，SIL OFL 1.1）：
  电量百分比数字与菜单字形。
