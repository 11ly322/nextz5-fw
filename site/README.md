# NextZ5 website

静态站点源码，当前同步到 **v4.0.0 稳定版 + v4.1.0 预发布**（C140 主线，C125 固件）。通过
`.github/workflows/pages.yml` 部署到 GitHub Pages（Pages source = **GitHub Actions**）。

## 文件

```text
site/
├─ index.html          概览 / 三张决策卡 / 功能 / 下载
├─ guide.html          完整使用教程（左侧常驻文档导航 + 搜索）
├─ docs.html           文档索引（按安全/功能/格式/开发分组，可筛选）
├─ disclaimer.html     免责声明
├─ 404.html
├─ robots.txt / sitemap.xml / .nojekyll
├─ assets/css/style.css
├─ assets/js/site.js
├─ assets/img/favicon.svg, og.png
└─ tools/og.html       OG 图模板
```

## 实用化改造

- 首页 hero 下方有 3 张决策卡：相机用户（绿）、开发者（蓝）、救砖/回原厂（红）；
- `guide.html` 与 `docs.html` 左侧有常驻文档导航（≥1200px 显示，移动端用“☰ 文档导航”抽屉）；
- 导航/文档索引支持关键字筛选（纯前端，不联网、无依赖）；
- 稿件的安全横幅使用 `#c0392b`，只用于风险；同一屏语义色不超过 3 处；
- 所有文档链接指向 GitHub 仓库实际路径，站内不复制文档正文。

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

- 版本号 `v4.0.0`（稳定）与 `v4.1.0`（预发布，未实机验证）、固件 `C125（01.50.01，版本页仍显示 C 1.50）`、
  模块 `v4.0.0 276,884 B / 5b48b7f9…`、`v4.1.0 269,144 B / 9e53eba2…` 出现在
  header、hero、release panel、guide、disclaimer 与 footer，更新版本时一起改；
- 下载链接指向 v4.0.0 / v4.1.0 资产名：`Z5APP.BIN`、`EG165099.BIN`、`SHA256SUMS.txt`、
  `LUT-1.L84 … LUT-10.L84`、`CUSTOMPC-FC01.NP3 … FC04.NP3`；LUT/配方下载后需按教程改名；
- 刷回原厂只引导用户用安装器生成的 `EG165050.BIN`，不要引导刷官网整包；站点不得发布固件恢复文件；
- 文档链接指向仓库新路径（`../docs/02-flashing/…`），修改文档目录时同步更新；
- 本目录不托管固件；下载一律指向 GitHub Releases；
- `404.html` 使用 `/nextz5-fw/` 绝对路径；改名或自定义域名时需要同步修改。

## 无障碍/行为

- 主题跟随保存的偏好，默认深色；
- 交互控件使用原生 button/details/checkbox；
- 清单用 localStorage 保存，无 JS 时退化为普通复选框；
- 无 JS 时内容仍可见；打印样式会移除导航。
