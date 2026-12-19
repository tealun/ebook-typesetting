---
name: ebook-typesetting
description: Typeset finished ebooks (EPUB, AZW3, A5 PDF) from Markdown book sources, existing EPUB files, or collected-article issues, with per-book themed covers, two-level TOCs, native PDF bookmarks, verified image embedding and a measured acceptance checklist. Use whenever a repository or manuscript is to be made into an ebook, an existing ebook needs a PDF edition, or a weekly collected-articles issue is produced.
version: 1.0.0
---

# 电子书排版 ebook-typesetting

把仓库、稿件和收藏文章做成能直接读的成品书。规矩全部来自实战交付，
不堆框架。每一条都是被真实项目验证过、或被真实翻车教训换来的。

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

- AZW3 用 Calibre 从定稿 EPUB 转制，转完校验文件头是 KF8（BOOKMOBI），
  不许拿旧版 EPUB 转完就报新版完成。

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

## frontmatter 配置（写在源稿里，可复现）

- 合并稿头部写 YAML frontmatter：title、subtitle、author、date、theme、
  page-size。命令行参数优先于 frontmatter，同名以命令行为准。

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
  链接注释数大于 0（可点击）；EPUB 的 nav 与 NCX 条目数一致。

- 图片核查：pdfimages 列出 PDF 的图片对象数，与源引用数对账；EPUB 解
  包逐个验证图片引用有实体文件。只看渲染图「好像有图」不算核查，第一
  轮曾因图片路径写错整本无图，靠 pdfimages 才发现。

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
  七套主题、frontmatter 配置、A5 与自定义尺寸。依赖 reportlab、pillow、
  fonttools，用 EBOOK_PYLIBS 指依赖目录、EBOOK_FONTS 指 TTF 字体目录。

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
