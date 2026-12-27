---
name: ebook-typesetting
description: "Typeset finished ebooks (EPUB, AZW3, A5 PDF) from Markdown book sources, existing EPUB files, or collected-article issues, with per-book themed covers, two-level TOCs, native PDF bookmarks, verified image embedding and a measured acceptance checklist. Use whenever a repository or manuscript is to be made into an ebook, an existing ebook needs a PDF edition, or a weekly collected-articles issue is produced."
argument-hint: "Describe the source (Markdown book repo, existing EPUB, or collected articles), the formats wanted (EPUB, AZW3, PDF), the PDF page size, the attribution rule, and the delivery folder."
user-invocable: true
disable-model-invocation: false
version: 1.4.0
display_name: 电子书排版
display_name_en: "Ebook Typesetting"
description_zh: "把 Markdown 仓库、现成 EPUB 或收藏文章排成成品电子书：EPUB、AZW3、A5 PDF 三格式，逐本主题色封面、两级目录、图片真嵌入并逐张对账，署名只写原作者，交付前按实测验收清单逐项核查。"
description_en: "Typeset finished ebooks (EPUB, AZW3, A5 PDF) from Markdown sources, existing EPUBs, or collected-article issues, with per-book themed covers, two-level TOCs, verified image embedding, original-author attribution only, and a measured acceptance checklist before delivery."
examples_zh:
  - "把这个仓库的文档排成一本电子书，EPUB、AZW3 和 A5 PDF 都要"
  - "给这本 EPUB 补一个 A5 的 PDF 版，目录页码要对得上"
examples_en:
  - "Typeset this Markdown repo into an ebook — EPUB, AZW3 and an A5 PDF"
  - "Make an A5 PDF edition of this EPUB with a real linked table of contents"
category: design
---

# 电子书排版 ebook-typesetting

把仓库、稿件和收藏文章做成能直接读的成品书。规矩全部来自实战交付，
不堆框架。每一条都是被真实项目验证过、或被真实翻车教训换来的。

## Conditional References

Load only what the request needs:

- Read [references/aesthetic-notes.md](references/aesthetic-notes.md) when deciding cover composition, chapter-page structure, or the display-versus-reading type split for a book: typesetting patterns migrated from the daily design study, each marked with its source and with how print rules translate to reflowable formats.

## 先定交付物与规格（动手前写死，不许边做边改）

- 先确认四件事并写进任务记录：输入形态、输出格式、存放位置、署名口径。
  缺一项就先问，不许猜着开工。

- 输入分三类，处理路线不同，先分清再动手：
  - Markdown 源成书（仓库 mdBook、GitBook 的 SUMMARY 收拢、单文件长稿）：
    章节顺序以源目录文件（SUMMARY、book.toml）为准，不按文件名想当然排序。
  - 已有 EPUB 补格式：EPUB 为母本，AZW3 用 Calibre 转制，PDF 从 EPUB 的
    XHTML 内容重排，不从 PDF 反向转 EPUB（质量打折，实测过）。
  - 收藏文章成刊（《推海拾遗》式）：先抓全正文与图片落本地缓存，再排版；
    目录按内容大类分组，不按日期分组；无意义标题改成有信息量的标题，
    改过的在章首标注原题。

- 输出默认三格式齐：EPUB、AZW3、PDF。只做其中一两种时在任务里写明原因。

- PDF 页面尺寸用 A5（148×210mm，中国常用 32 开）。要其他尺寸时用明确的
  毫米数说话，不用「大一点」这类模糊词。

- 交付位置按用户指定的云端文件夹交付，聊天里只报位置与链接，不靠聊天
  附件传大文件。上传后必须回读目标文件夹核对，见验收清单。

## 署名硬规则（违反即不合格）

- 基于用户 fork 的他人仓库排版成书时，书籍信息、版权页、来源说明里只写
  原作者和原仓库。fork 只是取材通道。

- 不许出现用户的名字，不许写他 fork 后的仓库名或地址，任何位置都不行，
  包括封面、元数据、页眉页脚、编后说明。

- 验收时对成品全文检索用户名与 fork 名，零命中才算过。EPUB 查解包后的
  全部文本与 OPF 元数据，PDF 查 pdftotext 全文。

## 空词条与缺字段处理原则（为学习而编的书）

- 书是给人读、给人学的，不是数据源的转录。数据源里只有词目、正文全空
  的词条不许空着进书，也不许凭记忆编造：从可核查的权威来源（Wiktionary
  词条页、公开词典数据集等）按书内同类词条的完整规格补齐，逐字段留出
  处记录（来源、查阅日期、义项对应关系），补词条在书内加注标明、编写
  说明里写清来源与编译口径（如中文释义系据英文义项译出）。

- 补不了的字段宁可按来源实情写通用说明并注明，不许为了「看起来完整」
  编词源、编拆解。不可拆分的词按书内既有惯例处理（如整词单语素），
  不硬拆词根。

- 缺字段先分清是数据源本身缺还是生成时丢：生成侧丢失是 bug，必须修
  管线重出；数据源本身缺的才走补齐流程。两者都要在审计/汇报里逐项
  报数，不许混报成一句「已处理」。

## 版式系统先行（正式规则，2026-12-21 由设计审美学习提炼：跨 3 天、7 条证据）

- 每本书开工先定固定件并全书不破例：章节页 HTML 结构、场景/篇章分隔符、
  图版组合 CSS 模板（整版图、图+文、双图、多图细节等 3–4 种轮换）、标题与
  正文的字体族与字重层级。图片再多、章节再长，也只在固定件内换内容，
  不逐章改结构。系列刊物另列「不可变清单」（往期识别元素），改版先守
  清单再动版式。

## EPUB 与 AZW3 规格

- 目录做两级：EPUB3 nav 加 NCX 双目录（部或大类到章），阅读器里能逐级
  展开。只做一级平铺目录不合格。

- 图片全部真嵌入并压缩：限宽 960px、JPEG 质量 70 是现行口径。引用了
  多少张就要嵌入多少张，逐张对账，零缺失。不许留占位符糊弄。

- 每章章首标阅读时长，目录页汇总全书总时长。口径写死：中文约 400 字
  每分钟，英文约 200 词每分钟，每张图约 9 秒。改口径要全书统一改并在
  汇报里说明。

- 封面逐本定主题色，系列刊物用固定骨架加逐期轮换配色，一眼能看出是
  同一套、又是不同一本。不用千篇一律的模板封面。

- 章节与源文件逐项对齐：源目录列了多少章就收多少章，0 漏。源里被注释
  掉或未列入目录的文件不擅自收录，在汇报里列明清单与数量，等用户点头
  才补附录。章节内容不删改，词源、拆解、例句这类事实内容查无实据不编造。

- AZW3 用 Calibre 从定稿 EPUB 转制，转完校验文件头是 KF8（BOOKMOBI，
  在文件偏移 60 处），不许拿旧版 EPUB 转完就报新版完成。本机 Calibre 的
  LD_LIBRARY_PATH 要指到 syslibs 的深一层 `usr/lib/x86_64-linux-gnu`，
  只指 syslibs 一层会报 Qt QColor 导入错误（管线脚本里的路径为准）。

## PDF 双引擎路线（按场景选，选错返工）

- ReportLab 原生路线（`scripts/md_to_pdf.py`）：输入是 Markdown 或合并稿
  时优先。可点击目录与 PDF 书签大纲在 multiBuild 里一次成型，不需要
  两遍回填页码。封面、目录、页眉页脚、主题配色都在脚本内，支持 A5 与
  任意自定义尺寸。

- HTML 打印路线（Chromium 或 WeasyPrint）：输入是已有 EPUB 或需要复刻
  EPUB 既有版式（如系列刊物）时用。从 EPUB 解包取 XHTML，套自有 print
  CSS 组装，封面沿用原书封面图与配色。
  - Chromium 不支持 CSS target-counter，目录真实页码靠两遍打印：第一遍
    定位每章起始页，回填目录后第二遍定版，定版后再复核一遍分页没漂移。
  - WeasyPrint 支持 target-counter，目录页码一次到位；但复杂版式与图片
    行为和 Chromium 有差异，换引擎必须重新抽查渲染，不许默认等效。

- 两条路线的成品都要过同一份验收清单，不许因为换了引擎就跳过核查。

## 目录与装帧（HTML 打印路线定版做法，实测验证）

- 目录不要传统的一行一条、点线拉满全宽的长目录：A5 版心内优先两栏
  紧凑排，部/编级行做通栏色带（底色+左边框）与节行分层，层级靠字号、
  字重、缩进区分；点线只在节行内引向页码。节多时目录可以跨页，但每行
  不许被拆开（break-inside: avoid）。

- 目录行有个实测裁切坑：标题含长括号串/长英文词时，flex 行的最小内容
  宽度会超过栏宽，行尾页码被栏边裁掉（曾只印出三位数页码的第一位）。
  标题单元格必须设 min-width: 0 + overflow-wrap: anywhere 让它能任意
  断行。修没修不能靠肉眼：抽样渲染目录页，再用 pdftotext -bbox 核页码
  词元是否完整、xMax 是否顶出栏边。

- 页眉页脚页码从打印环节原生实现：Chromium 走 CDP printToPDF 的
  displayHeaderFooter + headerTemplate/footerTemplate（页眉放书名/册名
  加细线分隔，页脚放居中页码）。禁止用 pypdf 逐页 merge_page 盖印——
  实测 1,600+ 页时逐页合并会把共享资源逐页复制，21.5MB 的正文胀到
  64MB。封面单独零边距打印（无页眉页脚），最后用 pypdf append 装配
  （对象级复制，不是逐页 merge，不膨胀）。

- 页码口径开工前定死并写进编写说明：封面不计页码、正文第一页（版权
  页）起编 1 是现行口径；目录印的页码、页脚页码、PDF 大纲落页三者
  必须同口径换算（大纲是物理页序，口径差一位时换算写进构建脚本）。

- 定位回填的 § 编号放在每个单元页首，颜色设为纸面同色（白）、小字号：
  版面上不可见，但 pdftotext 文本层仍可检索定位，两遍打印复核无漂移
  的老办法照用。

- 开编页（部/编的开场页）要成页：编名、一段编排说明、本编统计（节数、
  词数、建议时长），再给一份本编一览（节名+规模，多栏小字排）。领域
  级分隔页可只放说明与统计。不要只甩一个标题条就进正文。

- 脚注性说明（标记说明、口径注、数据源瑕疵注、补词条注）全书统一一
  种脚注样式（小字、弱化色、左边金线、浅底），不许一处写成正文段落、
  一处塞进括号里各行其是。

- 宽表格在 A5 窄版心必然换行碎：动手前先按列数与内容长度估页面密度。
  列宽按内容长度比例分配，单列最小 18mm；估完仍装不下时，先缩字号或
  转置表格，再不行把宽表拆成两段，不许硬塞出界。

## CJK 排版规则（ReportLab 路线，吸收自 any2pdf 的实战修复）

- 正文、标题、表格样式一律设 wordWrap='CJK'，否则英文词组会被从中间
  拆行，中英混排断行难看。

- 代码块先过 esc_code 处理（换行转 `<br/>`、空格转 `&nbsp;`）再进
  Paragraph，否则 ReportLab 把换行当空白，代码挤成一团。

- 源稿里粘连的合并标题（`# Part## Chapter` 写在一行）先预处理拆开
  再解析，不然整章层级全错。

- 画布直绘文字（封面、页眉、页脚）与 Paragraph 用同一套已注册的中文字
  体，不许让画布文字走英文字体渲染中文，年月日会变方框。

- 字体坑（实测）：Linux 自带的 Noto CJK TTC 是 CFF 轮廓，ReportLab 的
  TTFont 注册时直接报 postscript outlines are not supported。解法是先把
  TTC 里的 SC 子字体抽出、用 fontTools 加 Cu2QuPen 转成 TrueType glyf
  的 TTF 再注册。本机已转好的四款 TTF 放在部署工具目录，脚本用环境变量
  EBOOK_FONTS 指向它。换机器时先验证字体能注册，再开工排版。

- 字体坑二（实测）：上面转出的 Noto CJK SC TTF 整套缺 IPA 音标字形
  （fontTools 查 cmap：ˈ ɪ ə ː ʃ ʊ ɒ ʌ ŋ ɜ ɔ 等 14+ 码位缺失；系统
  TTC 原件同样缺，是字体家族本身不含 IPA，非转换丢失）。ReportLab 无
  字体回退，书里带音标就几乎词词出豆腐块。含 IPA 的书走 HTML 打印路
  线（Chromium 有 fontconfig 回退，DejaVu 补 IPA），或先换含 IPA 的字
  体并用 fontTools 查 cmap 实证覆盖后再用 ReportLab。开工前先查目标
  字体对本书关键字符集（IPA、CJK、生僻字）的 cmap 覆盖，不许排完才发现。

## 图片重压缩（ReportLab 路线，脚本内置、排版前自动执行）

- 不许把仓库原图直接塞进 PDF：原图 PNG 动辄几 MB 一本，成品体积失控
  （实测一本 63 图的书，不压缩 7.16MB、压缩后 3.45MB）。`md_to_pdf.py`
  嵌入前对每张图做重压缩预处理，只在临时副本上做，不动源图。

- 目标像素按实际印刷尺寸算：显示宽高（pt）/72 × 目标 DPI（默认 200，
  frontmatter `img-dpi` 或 CLI `--img-dpi`）。只缩小、不放大；原图比
  目标还小的保持原像素，只做格式优化。

- 格式判定写死，不许临场发挥：
  - 带透明通道的图：先按主题纸色底合成再按不透明图处理（纸面就是底
    色，视觉等价），不许直接转 JPEG 把透明区变黑。
  - 采样颜色数 ≤1024 的低色数图（线稿、示意图、扁平 UI）：保留 PNG
    （optimize），不转 JPEG 糊文字边缘。
  - 其余照片/截图类转 JPEG：默认质量 82（frontmatter `img-quality`
    或 CLI `--img-quality`）；文件名含 screenshot/screen/shot/截图
    的截图类质量 90，保文字锐度。

- 两条回退铁律：压缩候选不小于原图就用原图（绝不越压越大）；处理出
  任何异常就用原图（绝不丢图）。回退了几张要在汇报里报数，构建日志
  的 IMG 行有 recompressed / fallback / 前后字节三项实测。

## frontmatter 配置（写在源稿里，可复现）

- 合并稿头部写 YAML frontmatter：title、subtitle、author、date、theme、
  page-size、img-dpi、img-quality。命令行参数优先于 frontmatter，
  同名以命令行为准。

- 主题是一组角色色：封面色、强调色、墨色、弱化色、代码底色、纸色。
  逐本按题材定主题色（脚本内置 ink-green、deep-gold、journal-blue、
  chinese-red、ink-wash、nord-frost、github-light 七套，可用 theme-file
  传入 JSON 覆盖单个角色色）。

- 扉页、封底、水印目前是做法约定，未进脚本：需要时在 HTML 路线里以独
  立页面组件实现，或给 ReportLab 路线加对应 flowable 后再用，不许口头
  承诺已支持。

## 验收清单（逐项对证据，全过才许报完成）

- 页尺寸实测：pdfinfo 或 check_pdf.py 读第一页 mediabox，A5 应为
  419.53×595.28pt（148×210mm），误差 1.5pt 内。

- 章节对齐计数：成品章节数与源目录逐项对账，列出源数、成品数、差额
  与差额原因。EPUB 解包数 spine，PDF 用 check_pdf.py 的 --chapters
  逐章查首次出现页。

- 目录与书签：PDF 大纲条目数大于 0 且与一级、二级标题数对得上；目录页
  链接注释数大于 0（可点击）；EPUB 的 nav 与 NCX 条目数一致。HTML 打
  印路线另加一条全量核对：印刷目录的每个页码与大纲落页逐一比对（不是
  抽查），再随机翻 15 处核对标题确在落页上；比对脚本提取页码时注意排
  除线别误杀页首行（曾因 y 阈值误报缺页码，实测定位后再下结论）。

- 图片核查：pdfimages 列出 PDF 的图片对象数，与源引用数对账；EPUB 解
  包逐个验证图片引用有实体文件。只看渲染图「好像有图」不算核查，第一
  轮曾因图片路径写错整本无图，靠 pdfimages 才发现。ReportLab 路线另
  报图片重压缩账：源图总字节、压缩后总字节、回退原图张数（构建日志
  IMG 行），压缩后抽查含图页确认文字与线条仍清晰。

- 抽查渲染：封面页、目录页、正文页、表格页各渲染一页看图（pdftoppm），
  看版式、断行、图片、页眉页脚，不许只看文本抽取结果就报好。

- 署名检索：成品全文检索用户名与 fork 名，零命中（见署名硬规则）。

- 回读核对：上传目标文件夹后重新列目录，逐个文件确认只存在一份、
  大小与本地逐字节一致，再取回链接写进汇报。只报「已上传」不算完成。

- 汇报带证据账本：做了什么、每项的实测数字（页数、尺寸、体积、章节
  数、图片数、大纲数）、还剩什么缺口。查不到或没验证的明说未验证，
  不许推测填充。

## 脚本

- `scripts/md_to_pdf.py`：Markdown 文件或目录（按文件名排序合并）到
  A5 PDF，ReportLab 路线。含封面页、原生可点击目录与书签、页眉页脚、
  七套主题、frontmatter 配置、A5 与自定义尺寸、图片重压缩（见「图片
  重压缩」一节）。依赖 reportlab、pillow、fonttools，用 EBOOK_PYLIBS
  指依赖目录、EBOOK_FONTS 指 TTF 字体目录。

- `scripts/check_pdf.py`：验收核查，输出页数、页尺寸（pt 与 mm）、字节
  数、大纲条目数、链接注释数、图片对象数，可按 --expect-pagesize A5
  判尺寸、可按 --chapters 逐章查首次出现页。

- EPUB 路线沿用既有电子书管线（解包、重排、Calibre 转 AZW3），其两遍
  目录页码的 PDF 参考实现是《推海拾遗》的 build_pdf.py，不在本包内，
  用时按本技能的验收清单复核即可。

## 出处

- 本包吸收 lovstudio/any2pdf（MIT）的 ReportLab 路线、CJK 混排、frontmatter
  配置等做法，全部自有代码重写，逐条对应与协议声明见 NOTICE.md。
  any2pdf 不支持 A5 与自定义尺寸，本包补上。
