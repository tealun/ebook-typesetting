# ebook-typesetting（电子书排版技能）

把 Markdown 仓库、现成 EPUB、收藏文章做成成品电子书的排版技能包：
EPUB + AZW3 + PDF 三格式，逐本主题色封面、两级目录、图片真嵌入，
交付前逐项实测验收。

## 用法

- 技能本体看 `SKILL.md`：先定规格、署名硬规则、双引擎 PDF 路线、
  CJK 排版规则、验收清单。
- ReportLab 路线脚本（Markdown → A5 PDF，封面 + 可点击目录 + 书签）：

```bash
pip install reportlab pillow fonttools
python3 scripts/md_to_pdf.py --input book.md --output book.pdf
# 源稿头部可用 frontmatter 写 title / author / theme / page-size，
# 命令行参数优先。page-size 支持 A5（默认）/ A4 / Letter / 148x210mm。
# 图片嵌入前自动重压缩（200 DPI 缩放 + JPEG/PNG 智能判定，
# frontmatter img-dpi / img-quality 或 --img-dpi / --img-quality 可调）。
```

- 验收核查：

```bash
python3 scripts/check_pdf.py book.pdf --expect-pagesize A5 --chapters 第一章,第二章
```

## A5 规格

PDF 页面 148×210mm（中国常用 32 开），页边距上 17 / 下 16 / 左右 14mm，
页眉书名与作者、页脚居中页码配主题色短线，正文宋体 10.5pt 两端对齐。

## 出处

吸收 lovstudio/any2pdf（MIT，https://github.com/lovstudio/md2pdf ）的
ReportLab 原生书签与可点击目录、CJK 混排、frontmatter 配置等做法，
全部自有代码重写；A5 与自定义尺寸是 any2pdf 没有、本包补上的。
逐条对应与协议声明见 `NOTICE.md`。

## 结构

```
ebook-typesetting/
├── SKILL.md            # 技能入口（仓库字段 + WorkBuddy 上架字段）
├── agents/openai.yaml  # Codex 界面元数据
├── references/         # 条件引用：aesthetic-notes.md（审美学习迁移条目）
├── scripts/            # md_to_pdf.py（ReportLab 路线）、check_pdf.py（验收）、make_icon.py（图标）
├── NOTICE.md           # 出处与吸收说明（any2pdf / MIT）
├── LICENSE             # MIT
├── README.md
└── CHANGELOG.md
```

`skill.yaml` 是本机 Muse 侧元数据，只留本地，不进 WorkBuddy 包。

## 打包（WorkBuddy）

按 Tealun Dev PDCA 的 `build_suite.py` 口径打包：包内只含 `SKILL.md`、`LICENSE`、`NOTICE.md`、`references/**`、`scripts/**`；出文件夹版 `<name>.zip` 与 flat 版 `<name>-<version>-flat.zip` 两种。技能图标是独立的 512×512 PNG（`assets/icon-512.png`，由 `scripts/make_icon.py` 绘制），不进 zip，上传时在技能页面单独选。
