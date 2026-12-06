# 03-features：功能说明

本组说明“发布包里有什么功能、入口在哪、配置方式、已知问题”。具体实现与算法见各文档正文。

## 功能矩阵

| 文档 | 功能/范围 | 适用线 | 入口（摘要） | 配置/文件 |
| --- | --- | --- | --- | --- |
| [EXTENSIONS.md](EXTENSIONS.md) | Z5 Extensions 集成包：竖拍 UI、直方图、网格、DISP、B 门、胶片、日期水印等 | 1.9.x 历史线为主 | 设定菜单 / 扩展功能菜单 | 见文档 |
| [MAINLINE.md](MAINLINE.md) | 主线 WonderLantern B113：宽区域 AF、LUT 取景预览、柔焦、磨皮、i 菜单第 2 页等 | 2.x / 3.x 主线 | 相机原生菜单 + 模块菜单 | 见文档 |
| [LUT.md](LUT.md) | 机内 3D LUT（成片 + 取景预览）、WL3L 格式、九预设 | 1.7+ 历史线；2.x/3.x 主线 | `LUT设置` / `图像效果` | `LUT/1.WL3 … 10.WL3` |
| [IMPORT_LUT.md](IMPORT_LUT.md) | 自定义 LUT：`.cube` → WL3L，重采样、放卡、机内选择 | 1.7+ | 同上 | 同上 |
| [SOFT_FOCUS.md](SOFT_FOCUS.md) | 机内柔光：白柔/黑柔 × 三档 | 1.9.2 历史线；3.x 主线 | `柔光设置` / `图像效果` | 见文档 |

> 功能与配置以对应文档为准；两代产品线的固件/模块不能混搭。

## 阅读顺序

1. 先看 [MAINLINE.md](MAINLINE.md) 确认自己用的是主线还是历史线；
2. 按功能读 [EXTENSIONS.md](EXTENSIONS.md)（历史线集成包）或主线文档；
3. LUT 用户： [LUT.md](LUT.md) → [IMPORT_LUT.md](IMPORT_LUT.md)；
4. 柔光用户： [SOFT_FOCUS.md](SOFT_FOCUS.md)；
5. 安装/刷回原厂： [../02-flashing/README.md](../02-flashing/README.md)。

## 注意

- “已验证/未验证”、耗时、兼容性等状态以各文档原文为准，本页不复述、不放大；
- 第三方镜头兼容性、NP3 配方、配置路径等细节见对应文档与发布说明。
