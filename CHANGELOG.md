# Changelog

## 仓库基建 — 2026-12-28（不升版本）

- 新增 `scripts/build_package.py`：单技能 WorkBuddy 包构建脚本（校验 SKILL.md 的 WorkBuddy 字段与包规范，构建扁平包 dist/ebook-typesetting-<版本>.zip；技能自身的运行脚本照常进包，只排除构建脚本本身）。
- 新增 `docs/workbuddy-rules.md`：WorkBuddy 上架规则对照表单技能版，改写自 Tealun-Dev-PDCA 的同名文档。
- 新增 `.github/workflows/release.yml`：推送 `v*` tag 时自动校验、构建，并把 zip 附到 GitHub Release。
- WorkBuddy 包改由仓库构建：今后发版推 tag 出 Release 附包，不再手工打包上传。

## ebook-typesetting 1.4.0 — 2026-12-21

- 新增「版式系统先行」正式规则（设计审美学习跨 3 天、7 条证据提炼）：每本书开工先定固定件并全书不破例——章节页 HTML 结构、场景/篇章分隔符、图版组合 CSS 模板（3–4 种轮换）、标题与正文字体族与字重层级；系列刊物另列「不可变清单」，改版先守清单再动版式。
- references/aesthetic-notes.md 补 2026-12-21 条目 05（长书固定件只留两件）作为上条规则的证据留痕。

## ebook-typesetting 1.3.0 — 2026-12-20

- 新增「空词条与缺字段处理原则」：为学习而编的书，数据源全空的词条须从可核查权威来源（Wiktionary 等）按书内规格补齐并逐字段留出处、书内加注、编写说明载明口径；不许空着、不许编造；生成侧丢失与源侧缺失分开报数（《词根词族记单词》check/spot 补词条实战沉淀）。
- 新增「目录与装帧（HTML 打印路线定版做法）」：目录两栏紧凑排（部/编通栏色带、节行点线引页码）、页眉页脚页码用 CDP printToPDF 模板在打印环节原生实现（禁 pypdf 逐页 merge 盖印，实测会胀三倍体积）、封面单独打印后 append 装配、页码口径定死并写进编写说明、§ 定位码纸面同色不可见、开编页（说明+统计+本编一览）、脚注性说明统一一种样式。
- 目录裁切坑实测入册：flex 行标题最小内容宽度超栏宽会裁掉行尾页码，须 min-width: 0 + overflow-wrap: anywhere，并用 pdftotext -bbox 核页码词元完整。
- 字体坑二入册：本机转出的 Noto CJK SC TTF 整套缺 IPA 字形（fontTools cmap 实测），含音标的书须走 HTML 打印路线或先实证字体覆盖；开工前查 cmap 成规矩。
- AZW3 小节补 Calibre 的 LD_LIBRARY_PATH 深一层路径坑与 BOOKMOBI 偏移 60 的校验位置。
- 验收清单加严：HTML 打印路线须全量比对印刷目录页码与大纲落页（非抽查）+ 15 处翻页抽验，并注明提取脚本阈值误报的教训。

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
