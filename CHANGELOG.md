# Changelog

## ebook-typesetting 1.2.1 — 2026-12-19

- 技能图标换定版：生图稿由 Tealun 选定（打开的书 + 金缎带书签），新增 assets/ICON.md 记录来源；首版 PIL 程序化图标废弃。

## ebook-typesetting 1.2.0 — 2026-12-19

- 按 Tealun Dev PDCA 仓库形式重组：`SKILL.md` frontmatter 由 name/description/version 三字段补齐为并集——仓库六字段（新增 argument-hint、user-invocable、disable-model-invocation）+ WorkBuddy 上架字段（display_name、display_name_en、description_zh、description_en、examples_zh、examples_en、category=design）；正文新增 Conditional References 小节。正文原有规则未改语义。
- 新增 references/aesthetic-notes.md：收录设计审美学习第一课（2026-12-19）迁移的 6 项书籍排版条目，逐条带来源与转译注意事项。
- 新增 agents/openai.yaml、LICENSE（MIT，© Tealun）、scripts/make_icon.py 与 assets/icon-512.png（图标不进 WorkBuddy 包，上传时单独选）；README 补「结构」与「打包（WorkBuddy）」小节。
- NOTICE.md 中对自有技能的引用名同步为 print-design-delivery。

## ebook-typesetting 1.1.0 — 2026-12-19

- 图片重压缩（本包自有扩展）：嵌入前按印刷尺寸 × 200 DPI 缩放、透明图按纸色合成、低色数图保留 PNG、照片/截图转 JPEG（82 / 截图 90），候选不小于原图或处理异常一律回退原图。落点 scripts/md_to_pdf.py 的 prepare_image()。

## ebook-typesetting 1.0.0 — 2026-12-19

- 首版：EPUB/AZW3/A5 PDF 三格式排版，ReportLab 原生路线与 HTML 打印路线双引擎，CJK 排版规则，署名硬规则，实测验收清单。吸收 lovstudio/any2pdf（MIT）做法、自有代码重写，逐条对应见 NOTICE.md。
