# NextZ5 website

静态站点源码，当前同步到 **v3.0.0**（B113 统一模块 p3k）。通过
`.github/workflows/pages.yml` 部署到 GitHub Pages（Pages source = **GitHub Actions**）。

## 文件

```text
site/
├─ index.html          概览 / 功能 / 下载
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

## 发布

- 推送到 `main` 且改动 `site/**` 或 `.github/workflows/pages.yml` 时自动部署；
- 也可在 Actions 页面手动运行 `Deploy website`；
- 线上地址：<https://11ly322.github.io/nextz5-fw/>。

## 维护注意

- 版本号 `v3.0.0`、固件 `B108（01.50.01）`、模块 `156,296 B` 与 SHA-256 `8ce36dc9…` 出现在
  header、hero、release panel、guide、disclaimer 与 footer，更新版本时一起改；
- 下载链接指向 v3.0.0 资产名：`Z5APP.BIN`、`EG165099.BIN`、`SHA256SUMS.txt`、
  `LUT-1.WL3 … LUT-10.WL3`、`CUSTOMPC-FC01.NP3 … FC04.NP3`；LUT/配方下载后需按教程改名；
- 文档链接指向仓库新路径（`../docs/02-flashing/…`），修改文档目录时同步更新；
- 本目录不托管固件；下载一律指向 GitHub Releases；
- `404.html` 使用 `/nextz5-fw/` 绝对路径；改名或自定义域名时需要同步修改。

## 无障碍/行为

- 主题跟随保存的偏好，默认深色；
- 交互控件使用原生 button/details/checkbox；
- 清单用 localStorage 保存，无 JS 时退化为普通复选框；
- 无 JS 时内容仍可见；打印样式会移除导航。
