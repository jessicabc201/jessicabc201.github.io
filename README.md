# 指尖有温度 · 手作与瑜伽资料馆

把工作目录 `D:/00手工站点` 中历年积累的手工资料整理成的一套纯静态站点，可直接托管在 GitHub Pages 作为个人主页。

## 站点包含

| 页面 | 内容 |
| --- | --- |
| `index.html` | 首页、拼贴 Hero、九个分类抽屉、精选作品、案头笔记 |
| `gallery.html` | 231 件精选作品瀑布流，支持分类筛选、关键词搜索、大图灯箱与键盘翻页 |
| `tutorials.html` | 《冰花结饰品》课程、步骤说明摘录、丝带绣针法图谱 |
| `journal.html` | 徐汇华泾杯参赛作品、德国弗莱辛中学来访琵琶结交流 |
| `yoga.html` | 瑜伽老师课程视频（5 讲经络养护课与 5 段晨练，共 30 段）、分类筛选、弹窗播放器与呼吸节奏引导 |
| `archive.html` | 10 个原始目录、8,591 个文件的完整索引与子目录统计 |

- 精选图片：231 张 WebP（缩略图 + 预览大图），共约 **35.7 MB**。
- 瑜伽视频：30 段压缩后的 MP4（含封面），共约 **751 MB**，单文件最大 34.9 MB；整站约 **824 MB**，在 GitHub Pages 1 GB 上限内。原始 14 GB 高清视频仍保存在本地 `D:/00手工站点/瑜伽课/`。
- 零外部依赖：不引用 CDN、不调用后端，双击本地 `index.html` 即可完整预览。
- 已做隐私脱敏：页面不展示个人姓名、证件、账号与软件注册相关内容；灯箱中的原始路径只显示到目录层。

## 发布到 GitHub Pages

### 1. 新建仓库

在 GitHub 新建**公开仓库**，命名建议为 `jessicabc201.github.io`（这样主页地址就是 `https://jessicabc201.github.io`）。创建时不要勾选初始化 README，或创建后先 `git pull` 合并。

### 2. 推送站点（把 `jessicabc201` 改成你的 GitHub 用户名）

在本目录打开终端，执行：

```bash
cd "D:/00手工站点/手工与瑜伽站点"
git init
git add .
git commit -m "Build handmade & yoga archive site"
git branch -M main
git remote add origin https://github.com/jessicabc201/jessicabc201.github.io.git
git push -u origin main
```

### 3. 开启 Pages

进入仓库 **Settings → Pages → Build and deployment**，Source 选择 `Deploy from a branch`，Branch 选 `main`、目录选 `/ (root)`，保存。等待 1–2 分钟即可访问。

> 若创建的是普通仓库（如 `craft-garden`），访问地址为 `https://jessicabc201.github.io/craft-garden/`；本站点全部使用相对路径，两种仓库都能直接用。
> 也可以不使用命令行：在 GitHub 仓库页面点 **Add file → Upload files**，把本目录中的所有文件（含 `.nojekyll`）拖拽上传后提交即可。

### 4. 自定义署名与域名

- 修改各页面 `<title>`、`footer` 中的站点名称，以及 `index.html` 的 Hero 文案，加上你喜欢的昵称或署名。
- 如需绑定自定义域名，在仓库根目录新增 `CNAME` 文件（内容为域名），并在 Pages 设置中填写同一域名。

## 后续维护

| 需求 | 做法 |
| --- | --- |
| 更换/增加精选图片 | 修改 `tools/build_assets.py` 中的 `QUOTAS` 配额或过滤词，然后依次运行 `python tools/build_assets.py`、`python tools/build_archive.py`，再 `git add . && git commit && git push` |
| 更新瑜伽视频 | 原始视频放在 `D:/00手工站点/瑜伽课/`，依次运行 `python tools/build_yoga_videos.py` 和 `python tools/split_yoga_videos.py` 重新转码分段并同步 `assets/js/yoga-data.js`，再 `git add . && git commit && git push` |
| 修改作品标题与文案 | 图片对应关系在 `assets/data/gallery.json`，站点展示数据在 `assets/js/data.js`（由脚本同步生成） |
| 检查隐藏文件 | `.nojekyll` 是必需文件，用于避免 GitHub 忽略以 `_` 开头的目录；如在资源管理器中看不到，属正常现象 |

## 目录说明

```
手工与瑜伽站点/
├── index.html / gallery.html / tutorials.html / journal.html / yoga.html / archive.html / 404.html
├── assets/css/style.css
├── assets/js/app.js、data.js
├── assets/data/gallery.json、archive.json
├── assets/images/<分类>/          # 231 张精选 WebP，另含 yoga/ 视频封面
├── assets/videos/yoga/            # 30 段压缩瑜伽课程视频
├── assets/js/yoga-data.js         # 瑜伽课程清单（脚本生成）
├── tools/build_assets.py          # 图片精选与压缩脚本
├── tools/build_archive.py         # 完整资料目录索引脚本
├── tools/build_yoga_videos.py     # 瑜伽视频压缩与分段脚本
├── tools/split_yoga_videos.py     # 大视频无损再拆分脚本（≤36 MB/段）
└── .nojekyll
```
