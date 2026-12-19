# 出处与吸收说明 / NOTICE

本技能包是自有实战经验沉淀（2026 年 12 月一批仓库成书与《推海拾遗》周刊的
排版交付），同时吸收了一个外部开源技能的精华，特此注明出处。

## 外部来源：lovstudio/any2pdf（原名 md2pdf）

- 仓库：https://github.com/lovstudio/md2pdf （现名 any2pdf，技能名 lov-any2pdf）
- 协议：MIT License（仓库 LICENSE，本包查阅时点为 2026-12-19，仓库版本 1.1.2）
- 吸收方式：**只吸收思想与做法，全部用自有代码重写实现**，未复制其源代码。
  逐条对应关系：

| 吸收点 | any2pdf 出处 | 本包落点 |
|---|---|---|
| ReportLab 原生排版出 PDF，可点击目录与 PDF 书签大纲一次成型 | SKILL.md Architecture 第 6 项 Bookmark system；README "What You Get" | `scripts/md_to_pdf.py` 的 BookDoc.afterFlowable + TableOfContents + multiBuild |
| CJK 混排断行 wordWrap='CJK' | SKILL.md Hard-Won Lessons "CJK/Latin Word Wrapping" | md_to_pdf.py 正文/标题/表格样式 wordWrap="CJK" |
| 代码块保格式 esc_code（换行转 `<br/>`、空格转 `&nbsp;`） | SKILL.md Architecture 第 4 项、Hard-Won Lessons "Code Blocks Losing Line Breaks" | md_to_pdf.py 的 `esc_code()`（自有实现） |
| 合并标题预处理 `# Part## Chapter` 自动拆分 | SKILL.md Architecture 第 7 项 | md_to_pdf.py 的 `preprocess_md()`（自有实现） |
| frontmatter 驱动配置，CLI 参数优先于 frontmatter | SKILL.md Configuration Reference | md_to_pdf.py 的 `parse_frontmatter()` 与参数合并顺序 |
| 主题系统：一套主题定义页面底色、墨色、强调色、弱化色、边框、代码底色等角色色 | SKILL.md Themes | md_to_pdf.py 的 THEMES（六个角色色，主题名与配色为自有） |
| 智能表格列宽：按内容长度比例分配、单列最小 18mm | SKILL.md Architecture 第 5 项 | md_to_pdf.py 表格分支的 weights 计算 |
| 图片缩放进版心、加载失败落兜底文字不整本失败 | SKILL.md Architecture 第 8 项 | md_to_pdf.py 图片分支 |
| 封面页、扉页、封底、水印的组件化做法 | README "What You Get" | 本包已实现封面页（主题色整页 + 标题块）；扉页/封底/水印列入 SKILL.md 做法，未进脚本，见缺口说明 |

- any2pdf **没有**而本包补上的：页面尺寸 A5（148×210mm）与任意 WxH 自定义尺寸
  （any2pdf 的 `--page-size` 只有 A4/Letter，见其 SKILL.md Configuration Reference
  与 scripts/md2pdf.py 的参数定义）。本包 `parse_pagesize()` 自行实现。
- 图片重压缩（v1.1.0，本包自有扩展，any2pdf 无此环节）：嵌入前按印刷
  尺寸 × 200 DPI 缩放、透明图按纸色合成、低色数图保留 PNG、照片/截图
  转 JPEG（82 / 截图 90），候选不小于原图或处理异常一律回退原图。
  落点 `md_to_pdf.py` 的 `prepare_image()`，规则见 SKILL.md「图片重压缩」。
- 字体坑（本包实测，any2pdf 未提）：Linux 发行版自带的 Noto CJK TTC 是 CFF
  轮廓，ReportLab 的 TTFont 不支持，会报 "postscript outlines are not supported"。
  解法见 SKILL.md 的字体一节（转 TrueType glyf 的 TTF 后再注册）。

## 自有来源

- EPUB/AZW3 管线与验收口径来自本机电子书管线（《推海拾遗》与 2026-12-19
  第一批 7 本仓库成书的实战记录），包括：EPUB3 nav + NCX 两级目录、图片真
  嵌入加压缩、阅读时长口径、两遍打印回填目录真实页码（HTML 路线）、逐本
  主题色封面、章节与源文件逐项对齐 0 漏、上传后回读核对。
- 写作路数参照自有技能 print-design-delivery：不堆框架，把真实项目里验证
  过的硬规矩写成可执行条目，先定交付物与规格，交付逐项回读核对。
