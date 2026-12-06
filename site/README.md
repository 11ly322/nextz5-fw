# NextZ5 website sources

**状态：历史站点源码（v1.8.0 时期），尚未同步到当前 v3.0.0。**
仓库当前 GitHub Pages 由根目录 `index.html` 提供；本目录暂不参与线上发布。

## 文件

```text
site/
├─ index.html          概览 / 功能 / 下载（v1.8.0 时期）
├─ guide.html          完整使用教程
├─ disclaimer.html     免责声明
├─ 404.html
├─ robots.txt / sitemap.xml / .nojekyll
├─ assets/css/style.css
├─ assets/js/site.js
├─ assets/img/favicon.svg, og.png
└─ tools/og.html       OG 图模板
```

## 本地预览

```powershell
python -m http.server 8080 --directory site
# http://localhost:8080/
```

或直接打开 `site/index.html`。

## 维护注意

- 版本号 `v1.8.0` 出现在 header meta、hero、release panel、guide、disclaimer、footer 与
  下载 URL 中；若同步到新版本，必须一起改，并核对 Release 资产名；
- 文档链接（`guide.html`）已改为仓库新路径：`../docs/02-flashing/FLASHING.md`、
  `../docs/02-flashing/SAPP_RESCUE.md`；
- 本目录不托管固件；下载一律指向 GitHub Releases；
- `404.html` 使用 `/nextz5-fw/` 绝对路径；改名或自定义域名时需要同步修改；
- 若要改用 GitHub Actions 发布本目录，需要把仓库 Pages source 切到 **GitHub Actions**
  并加入对应 workflow（当前未加入，待确认）。

## 无障碍/行为（沿用原说明）

- 主题跟随保存的偏好，默认深色；
- 交互控件使用原生 button/details/checkbox；
- 清单用 localStorage 保存，无 JS 时退化为普通复选框；
- 无 JS 时内容仍可见；打印样式会移除导航。
