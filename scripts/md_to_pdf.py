#!/usr/bin/env python3
"""md_to_pdf.py — Markdown 合并稿 → A5 书籍 PDF（ReportLab 原生排版路线）。

自有实现，设计要点（出处见包内 NOTICE.md）：
- ReportLab Platypus + TableOfContents + afterFlowable 书签：可点击目录与
  PDF 大纲一次 multiBuild 成型，不需要两遍回填页码。
- CJK 混排：正文样式 wordWrap='CJK'；代码块 esc_code 保换行与缩进；
  合并标题预处理（`# Part## Chapter` 自动拆分）。以上三点吸收自
  lovstudio/any2pdf（MIT）的实战修复，均为思想重写实现。
- frontmatter 驱动配置（title/author/theme/page-size/...），CLI 优先。
- 页面尺寸支持 A5（148x210mm，默认）/ A4 / Letter / 自定义 WxH（mm）。
- 主题系统：每套主题定义 cover/accent/ink/faded/codebg/paper 六个角色色。
- 图片按版心等比缩放，加载失败时落一行兜底文字而不是整本失败。
- 图片嵌入前先重压缩（见 prepare_image）：按实际印刷尺寸与目标 DPI
  （默认 200）等比缩小、永不放大；照片/截图类转 JPEG（默认质量 82，
  截图类 90 保文字锐度），低色数线稿/图形类保留 PNG，带透明通道的先
  按纸色底合成再转；候选文件不小于原图时回退原图，处理失败也回退
  原图，绝不丢图。压缩只在临时副本上做，不动源图。参数可经
  frontmatter（img-dpi / img-quality）或 CLI 调整。
- 表格列宽按内容长度比例分配，单列最小 18mm（any2pdf 的 smart widths）。

依赖：reportlab、pillow、fonttools（TTC 字体子字体定位）。
字体：自动在常见路径找 Noto Serif/Sans CJK（.ttc/.otf/.ttf），找不到时报错
并给出候选路径，不静默用无中文字体出 □。

用法：
  python3 md_to_pdf.py --input book.md --output book.pdf
  python3 md_to_pdf.py --input chapters_dir/ --output book.pdf --title 书名
目录输入时按文件名排序合并各 .md 文件。
"""
import argparse, hashlib, html, json, re, sys, tempfile
from pathlib import Path

import os
for _p in (os.environ.get("EBOOK_PYLIBS"),):
    if _p and _p not in sys.path: sys.path.insert(0, _p)

from reportlab.lib.pagesizes import A4, A5, LETTER
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, PageBreak, Image, Table, TableStyle,
                                KeepTogether, HRFlowable)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas

# ---------------- 主题 ----------------
THEMES = {
    "ink-green":   dict(cover="#1E4634", accent="#C98A1B", ink="#1d1d1f", faded="#6e6e73", codebg="#f2f4f1", paper="#ffffff"),
    "deep-gold":   dict(cover="#123B33", accent="#E0B45C", ink="#1d1d1f", faded="#6e6e73", codebg="#f4f4f0", paper="#ffffff"),
    "journal-blue": dict(cover="#1F3A5F", accent="#2E6DA4", ink="#1d1d1f", faded="#6e6e73", codebg="#f0f3f7", paper="#ffffff"),
    "chinese-red": dict(cover="#7A1F1F", accent="#B03A2E", ink="#221d1a", faded="#7a6f66", codebg="#faf3ec", paper="#fffdf7"),
    "ink-wash":    dict(cover="#2B2B2B", accent="#595959", ink="#1a1a1a", faded="#737373", codebg="#f5f5f5", paper="#ffffff"),
    "nord-frost":  dict(cover="#2E3440", accent="#5E81AC", ink="#2E3440", faded="#6b7686", codebg="#eceff4", paper="#ffffff"),
    "github-light": dict(cover="#24292E", accent="#0366D6", ink="#24292e", faded="#6a737d", codebg="#f6f8fa", paper="#ffffff"),
}

FONT_CANDIDATES = []
_fd = os.environ.get("EBOOK_FONTS")
if _fd:
    FONT_CANDIDATES.append(tuple(str(Path(_fd) / n) for n in (
        "NotoSerifCJK-Regular-SC.ttf", "NotoSerifCJK-Bold-SC.ttf",
        "NotoSansCJK-Regular-SC.ttf", "NotoSansCJK-Bold-SC.ttf")))
FONT_CANDIDATES += [
    ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
     "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
     "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
     "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
    ("/usr/share/fonts/truetype/noto/NotoSerifCJK-Regular.ttc",
     "/usr/share/fonts/truetype/noto/NotoSerifCJK-Bold.ttc",
     "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
     "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc"),
]

def _ttc_sc_index(path):
    """在 TTC 里定位 SC 子字体的下标（靠 name 表里的 full name 含 'SC'）。"""
    try:
        from fontTools.ttLib import TTCollection
        tc = TTCollection(path)
        for i, f in enumerate(tc.fonts):
            name = ""
            for rec in f["name"].names:
                if rec.nameID == 4:
                    try: name = rec.toUnicode()
                    except Exception: pass
                    if " SC" in name or name.endswith("SC"): return i
        return 0
    except Exception:
        return 2  # Noto CJK TTC 常见顺序 JP/KR/SC

def register_fonts():
    for serif_r, serif_b, sans_r, sans_b in FONT_CANDIDATES:
        if all(Path(p).exists() for p in (serif_r, serif_b, sans_r, sans_b)):
            kw = {} if serif_r.endswith(".ttf") else None
            if kw is None:  # TTC：需定位 SC 子字体，且 CFF 轮廓 ReportLab 不支持，会直接报错
                idx = _ttc_sc_index(serif_r)
                pdfmetrics.registerFont(TTFont("Serif", serif_r, subfontIndex=idx))
                pdfmetrics.registerFont(TTFont("Serif-Bold", serif_b, subfontIndex=_ttc_sc_index(serif_b)))
                pdfmetrics.registerFont(TTFont("Sans", sans_r, subfontIndex=_ttc_sc_index(sans_r)))
                pdfmetrics.registerFont(TTFont("Sans-Bold", sans_b, subfontIndex=_ttc_sc_index(sans_b)))
            else:
                pdfmetrics.registerFont(TTFont("Serif", serif_r))
                pdfmetrics.registerFont(TTFont("Serif-Bold", serif_b))
                pdfmetrics.registerFont(TTFont("Sans", sans_r))
                pdfmetrics.registerFont(TTFont("Sans-Bold", sans_b))
            pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif", boldItalic="Serif-Bold")
            pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans", boldItalic="Sans-Bold")
            return
    raise SystemExit("找不到 Noto CJK 字体，请安装 fonts-noto-cjk 后重试")

# ---------------- 图片重压缩 ----------------
IMG_STATS = {"count": 0, "orig_bytes": 0, "new_bytes": 0, "fallback": 0}
_IMG_CACHE = {}
_SCREENSHOT_HINT = re.compile(r"screenshot|screen|shot|截图|截屏", re.I)

def _sampled_color_count(im, limit=1024):
    """采样估算颜色数：超过 limit 返回 limit+1（判定为照片/截图类）。"""
    small = im.convert("RGB")
    small.thumbnail((128, 128))
    got = small.getcolors(128 * 128)
    if got is None or len(got) > limit:
        return limit + 1
    return len(got)

def prepare_image(src, disp_w_pt, disp_h_pt, cfg, paper_hex="#ffffff"):
    """排版前图片重压缩：返回可嵌入的本地路径（优先临时压缩副本）。

    规则（与 SKILL.md「图片重压缩」一节一致）：
    - 目标像素 = 印刷尺寸(pt)/72 × dpi（默认 200），只缩小不放大；
    - 带透明通道：先按纸色底合成再按不透明图处理（纸面即底色，视觉等价）；
    - 截图类（文件名含 screenshot/screen/shot/截图）：JPEG 质量 90；
    - 低色数（采样 ≤1024 色）线稿/图形：保留 PNG（optimize），不转 JPEG 糊边；
    - 其余照片/截图：JPEG，质量 = cfg quality（默认 82）；
    - 候选结果不小于原图、或处理中任何异常：回退原图，绝不丢图。
    """
    key = None
    try:
        st = src.stat()
        raw_key = f"{src.resolve()}|{st.st_mtime_ns}|{st.st_size}|{disp_w_pt:.1f}x{disp_h_pt:.1f}|{cfg['dpi']}|{cfg['quality']}|{paper_hex}"
        key = hashlib.sha1(raw_key.encode()).hexdigest()
        if key in _IMG_CACHE:
            return _IMG_CACHE[key]
        from PIL import Image as PILImage
        orig_bytes = st.st_size
        im = PILImage.open(src)
        im.load()
        # 透明通道 → 纸色底合成
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        if has_alpha:
            rgba = im.convert("RGBA")
            if rgba.getchannel("A").getextrema()[0] < 255:
                paper = tuple(int(paper_hex.lstrip("#")[i:i+2], 16) for i in (0, 2, 4)) + (255,)
                bg = PILImage.new("RGBA", rgba.size, paper)
                im = PILImage.alpha_composite(bg, rgba).convert("RGB")
            else:
                im = rgba.convert("RGB")
        elif im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        # 按印刷尺寸 × dpi 等比缩小（不放大）
        max_w = max(1, round(disp_w_pt / 72 * cfg["dpi"]))
        max_h = max(1, round(disp_h_pt / 72 * cfg["dpi"]))
        if im.width > max_w or im.height > max_h:
            im.thumbnail((max_w, max_h), PILImage.LANCZOS)
        cache_dir = cfg["cache_dir"]
        cache_dir.mkdir(parents=True, exist_ok=True)
        if _sampled_color_count(im) <= 1024:
            out = cache_dir / f"{key}.png"
            im.save(out, "PNG", optimize=True)
        else:
            q = 90 if _SCREENSHOT_HINT.search(src.name) else cfg["quality"]
            out = cache_dir / f"{key}.jpg"
            im.convert("RGB").save(out, "JPEG", quality=q, optimize=True)
        new_bytes = out.stat().st_size
        if new_bytes >= orig_bytes:  # 压完反而更大 → 用原图
            _IMG_CACHE[key] = src
            IMG_STATS["fallback"] += 1
            return src
        _IMG_CACHE[key] = out
        IMG_STATS["count"] += 1
        IMG_STATS["orig_bytes"] += orig_bytes
        IMG_STATS["new_bytes"] += new_bytes
        return out
    except Exception:
        if key: _IMG_CACHE[key] = src
        IMG_STATS["fallback"] += 1
        return src

# ---------------- frontmatter ----------------
def parse_frontmatter(text):
    fm = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            for line in text[3:end].splitlines():
                m = re.match(r"\s*([\w-]+)\s*:\s*(.+?)\s*$", line)
                if m: fm[m.group(1)] = m.group(2).strip('"').strip("'")
            text = text[end + 4:]
    return fm, text

# ---------------- Markdown → flowables ----------------
def esc_code(s):
    """代码块保格式：换行转 <br/>、空格转 &nbsp;（吸收自 any2pdf 的 esc_code 思路）。"""
    return html.escape(s).replace(" ", "&nbsp;").replace("\n", "<br/>")

def inline(s):
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r'<font face="Sans" size="8.5">\1</font>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<link href="\2" color="#2E6DA4">\1</link>', s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s

def preprocess_md(text):
    """合并标题拆分：`# Part## Chapter` → 两行（吸收自 any2pdf 的 _preprocess_md 思路）。"""
    return re.sub(r"^(#{1,6}\s*[^\n#]*?)(#{1,6}\s)", r"\1\n\2", text, flags=re.M)

class BookDoc(BaseDocTemplate):
    def __init__(self, filename, pagesize, theme, meta, **kw):
        super().__init__(filename, pagesize=pagesize, leftMargin=14*mm, rightMargin=14*mm,
                         topMargin=17*mm, bottomMargin=16*mm,
                         title=meta.get("title", ""), author=meta.get("author", ""), **kw)
        self.theme, self.meta = theme, meta
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="main")
        cover_frame = Frame(0, 0, pagesize[0], pagesize[1], id="cover",
                            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="Cover", frames=[cover_frame], onPage=self._cover_bg),
            PageTemplate(id="Body", frames=[frame], onPage=self._furniture),
        ])
    def _cover_bg(self, canv, doc):
        # 注意：multiBuild 多遍构建时每遍都会调用，不能用一次性闩锁，
        # 否则最后一遍成品会丢背景（实测教训）。
        t = self.theme
        canv.saveState()
        canv.setFillColor(colors.HexColor(t["cover"]))
        canv.rect(0, 0, self.pagesize[0], self.pagesize[1], stroke=0, fill=1)
        canv.setStrokeColor(colors.HexColor(t["accent"]))
        canv.setLineWidth(2.2)
        canv.line(14*mm, self.pagesize[1] - 30*mm, 40*mm, self.pagesize[1] - 30*mm)
        canv.restoreState()

    def _furniture(self, canv, doc):
        if doc.page == 1: return
        t = self.theme
        canv.saveState()
        canv.setFont("Sans", 7.5)
        canv.setFillColor(colors.HexColor(t["faded"]))
        canv.drawString(self.leftMargin, self.pagesize[1] - 10.5*mm, self.meta.get("title", ""))
        canv.drawRightString(self.pagesize[0] - self.rightMargin, self.pagesize[1] - 10.5*mm,
                             self.meta.get("author", ""))
        canv.setStrokeColor(colors.HexColor(t["accent"]))
        canv.setLineWidth(0.7)
        canv.line(self.pagesize[0]/2 - 4.5*mm, 9*mm, self.pagesize[0]/2 + 4.5*mm, 9*mm)
        canv.setFont("Sans", 8.5)
        canv.drawCentredString(self.pagesize[0]/2, 11.5*mm, str(doc.page))
        canv.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style in ("H1", "H2"):
                text = flowable.getPlainText()
                level = 0 if style == "H1" else 1
                key = f"h{level}-{abs(hash(text)) % 10**8}-{self.seq.nextf('toc')}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level=level, closed=(level > 0))
                self.notify("TOCEntry", (level, text, self.page, key))

def build_styles(theme):
    ink = colors.HexColor(theme["ink"]); accent = colors.HexColor(theme["accent"])
    faded = colors.HexColor(theme["faded"]); codebg = colors.HexColor(theme["codebg"])
    S = {}
    S["Body"] = ParagraphStyle("Body", fontName="Serif", fontSize=10.5, leading=19.5,
                               alignment=TA_JUSTIFY, textColor=ink, wordWrap="CJK",
                               spaceAfter=4)
    S["H1"] = ParagraphStyle("H1", fontName="Serif-Bold", fontSize=19, leading=27,
                             textColor=ink, spaceBefore=6, spaceAfter=12, wordWrap="CJK")
    S["H2"] = ParagraphStyle("H2", fontName="Serif-Bold", fontSize=14.5, leading=22,
                             textColor=ink, spaceBefore=14, spaceAfter=6, wordWrap="CJK",
                             keepWithNext=1)
    S["H3"] = ParagraphStyle("H3", fontName="Sans-Bold", fontSize=11.5, leading=18,
                             textColor=ink, spaceBefore=10, spaceAfter=4, wordWrap="CJK",
                             keepWithNext=1)
    S["H4"] = ParagraphStyle("H4", fontName="Sans-Bold", fontSize=10.5, leading=16,
                             textColor=ink, spaceBefore=8, spaceAfter=3, wordWrap="CJK")
    S["Quote"] = ParagraphStyle("Quote", parent=S["Body"], leftIndent=10,
                                textColor=colors.HexColor("#3a3a3c"), borderPadding=(2, 2, 2, 8))
    S["Code"] = ParagraphStyle("Code", fontName="Sans", fontSize=8, leading=12.5,
                               backColor=codebg, borderPadding=(6, 6, 6, 6), wordWrap="CJK")
    S["Bullet"] = ParagraphStyle("Bullet", parent=S["Body"], leftIndent=12, bulletIndent=2,
                                 spaceAfter=2)
    S["Cell"] = ParagraphStyle("Cell", fontName="Serif", fontSize=8.4, leading=12.5,
                               textColor=ink, wordWrap="CJK")
    S["CellH"] = ParagraphStyle("CellH", fontName="Sans-Bold", fontSize=8.4, leading=12.5,
                                textColor=colors.white, wordWrap="CJK")
    S["Caption"] = ParagraphStyle("Caption", fontName="Sans", fontSize=8, leading=12,
                                  alignment=TA_CENTER, textColor=faded)
    S["TOC1"] = ParagraphStyle("TOC1", fontName="Sans-Bold", fontSize=11, leading=20,
                               textColor=ink, leftIndent=0)
    S["TOC2"] = ParagraphStyle("TOC2", fontName="Sans", fontSize=9.5, leading=16,
                               textColor=ink, leftIndent=12)
    return S

def md_to_story(md, base_dir, S, theme, meta, img_cfg=None):
    story = []
    lines = md.splitlines()
    i, n = 0, len(lines)
    first_h1 = True
    while i < n:
        line = lines[i]
        # 代码围栏
        if line.strip().startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            story.append(Paragraph(esc_code("\n".join(buf)), S["Code"]))
            story.append(Spacer(1, 4))
            continue
        # 表格
        if line.strip().startswith("|") and i + 1 < n and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i+1]):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(cells); i += 1
            if len(rows) >= 2:
                header, body = rows[0], rows[2:] if len(rows) > 2 else []
                ncol = len(header)
                data = [[Paragraph(inline(c), S["CellH"]) for c in header]]
                for r in body:
                    r = (r + [""] * ncol)[:ncol]
                    data.append([Paragraph(inline(c), S["Cell"]) for c in r])
                # 智能列宽：按内容长度比例分配，单列最小 18mm
                frame_w = 120 * mm
                weights = []
                for c in range(ncol):
                    weights.append(max(4, max([len(header[c])] + [len(rr[c]) for rr in body])))
                total = sum(weights)
                widths = [max(18*mm, frame_w * w / total) for w in weights]
                scale = frame_w / sum(widths)
                widths = [w * scale for w in widths]
                tbl = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(theme["cover"])),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dcdce0")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]))
                story.append(Spacer(1, 3)); story.append(tbl); story.append(Spacer(1, 6))
            continue
        # 标题
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                if not first_h1: story.append(PageBreak())
                first_h1 = False
                story.append(Spacer(1, 8))
                story.append(Paragraph(inline(text), S["H1"]))
                story.append(HRFlowable(width="18%", thickness=2.2, hAlign="LEFT",
                                        color=colors.HexColor(theme["accent"]),
                                        spaceBefore=0, spaceAfter=10))
            elif level == 2:
                story.append(Paragraph(inline(text), S["H2"]))
            elif level == 3:
                story.append(Paragraph(inline(text), S["H3"]))
            else:
                story.append(Paragraph(inline(text), S["H4"]))
            i += 1; continue
        # 分隔线
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", line):
            story.append(Spacer(1, 6)); i += 1; continue
        # 图片独占行
        m = re.match(r"^\s*!\[(.*?)\]\(([^)]+)\)\s*$", line)
        if m:
            alt, src = m.group(1), m.group(2)
            p = (base_dir / src) if not src.startswith(("http://", "https://", "/")) else Path(src)
            if p.exists():
                try:
                    from PIL import Image as PILImage
                    iw, ih = PILImage.open(p).size
                    w = min(120*mm, iw * 72 / 96)  # px@96dpi → pt
                    h = w * ih / iw
                    if h > 150*mm: h, w = 150*mm, 150*mm * iw / ih
                    embed = prepare_image(p, w, h, img_cfg, theme.get("paper", "#ffffff")) if img_cfg else p
                    story.append(Image(str(embed), width=w, height=h, hAlign="CENTER"))
                except Exception:
                    story.append(Paragraph(f"[图片：{html.escape(alt or src)}]", S["Caption"]))
            else:
                story.append(Paragraph(f"[图片缺失：{html.escape(alt or src)}]", S["Caption"]))
            if alt: story.append(Paragraph(html.escape(alt), S["Caption"]))
            story.append(Spacer(1, 4)); i += 1; continue
        # 引用块
        if line.strip().startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i])); i += 1
            story.append(Paragraph(inline(" ".join(buf)), S["Quote"]))
            continue
        # 列表
        if re.match(r"^\s*([-*]|\d+[.、])\s+", line):
            while i < n and re.match(r"^\s*([-*]|\d+[.、])\s+", lines[i]):
                item = re.sub(r"^\s*([-*]|\d+[.、])\s+", "", lines[i])
                story.append(Paragraph(inline(item), S["Bullet"], bulletText="·"))
                i += 1
            story.append(Spacer(1, 2)); continue
        # 空行
        if not line.strip():
            i += 1; continue
        # 普通段落（合并连续行）
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#{1,4}\s|```|\||\s*([-*]|\d+[.、])\s+|>)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        story.append(Paragraph(inline("".join(buf) if re.search(r"[\u4e00-\u9fff]", buf[0]) else " ".join(buf)), S["Body"]))
    return story

def cover_story(S, theme, meta, pagesize):
    from reportlab.platypus import NextPageTemplate
    story = [NextPageTemplate("Body")]
    story.append(Spacer(1, pagesize[1] * 0.30))
    title_style = ParagraphStyle("CoverTitle", fontName="Serif-Bold", fontSize=30, leading=42,
                                 textColor=colors.white, wordWrap="CJK")
    sub_style = ParagraphStyle("CoverSub", fontName="Sans", fontSize=12.5, leading=20,
                               textColor=colors.HexColor(theme["accent"]), wordWrap="CJK")
    auth_style = ParagraphStyle("CoverAuth", fontName="Sans", fontSize=10.5, leading=16,
                                textColor=colors.white, wordWrap="CJK")
    pad = 14 * mm
    inner = [[Paragraph(html.escape(meta.get("title", "")), title_style)],
             [Paragraph(html.escape(meta.get("subtitle", "")), sub_style)] if meta.get("subtitle") else [Spacer(1, 1)],
             [Spacer(1, 16)],
             [Paragraph(html.escape(meta.get("author", "")), auth_style)],
             [Paragraph(html.escape(meta.get("date", "")), auth_style)]]
    t = Table([[c] for c in inner], colWidths=[pagesize[0] - 2 * pad])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), pad),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story.append(t)
    story.append(PageBreak())
    return story

def parse_pagesize(spec):
    spec = (spec or "A5").strip()
    if spec.upper() == "A5": return A5
    if spec.upper() == "A4": return A4
    if spec.upper() == "LETTER": return LETTER
    m = re.match(r"^(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)(mm)?$", spec.replace(" ", ""))
    if m: return (float(m.group(1)) * mm, float(m.group(2)) * mm)
    raise SystemExit(f"无法识别的 page-size: {spec}（可用 A5/A4/Letter 或 148x210mm）")

def main():
    ap = argparse.ArgumentParser(description="Markdown 合并稿 → A5 书籍 PDF（ReportLab 路线）")
    ap.add_argument("--input", required=True, help="Markdown 文件或含 .md 的目录")
    ap.add_argument("--output", required=True)
    ap.add_argument("--title"); ap.add_argument("--author"); ap.add_argument("--subtitle")
    ap.add_argument("--date"); ap.add_argument("--theme", default=None)
    ap.add_argument("--theme-file", default=None)
    ap.add_argument("--page-size", default=None, help="A5（默认）/A4/Letter/148x210mm")
    ap.add_argument("--no-cover", action="store_true")
    ap.add_argument("--no-toc", action="store_true")
    ap.add_argument("--img-dpi", type=int, default=None, help="图片重压缩目标 DPI（默认 200，frontmatter img-dpi 可设）")
    ap.add_argument("--img-quality", type=int, default=None, help="图片 JPEG 质量（默认 82，frontmatter img-quality 可设）")
    args = ap.parse_args()

    register_fonts()
    inp = Path(args.input)
    if inp.is_dir():
        files = sorted(inp.glob("*.md"))
        if not files: raise SystemExit(f"目录内没有 .md 文件: {inp}")
        raw = "\n\n".join(f.read_text(encoding="utf-8") for f in files)
        base_dir = inp
    else:
        raw = inp.read_text(encoding="utf-8")
        base_dir = inp.parent
    fm, body = parse_frontmatter(raw)
    meta = dict(title=fm.get("title", ""), author=fm.get("author", ""),
                subtitle=fm.get("subtitle", ""), date=fm.get("date", ""))
    for k in ("title", "author", "subtitle", "date"):
        v = getattr(args, k)
        if v: meta[k] = v
    if not meta["title"]:
        m = re.search(r"^#\s+(.+)$", body, re.M)
        meta["title"] = m.group(1).strip() if m else inp.stem
    theme_name = args.theme or fm.get("theme", "ink-green")
    if args.theme_file:
        theme = {**THEMES["ink-green"], **json.loads(Path(args.theme_file).read_text(encoding="utf-8"))}
    else:
        if theme_name not in THEMES: raise SystemExit(f"未知主题 {theme_name}，可选: {', '.join(THEMES)}")
        theme = THEMES[theme_name]
    pagesize = parse_pagesize(args.page_size or fm.get("page-size", "A5"))
    img_cfg = {"dpi": args.img_dpi or int(fm.get("img-dpi", 200)),
               "quality": args.img_quality or int(fm.get("img-quality", 82)),
               "cache_dir": Path(tempfile.mkdtemp(prefix="md2pdf-img-"))}
    S = build_styles(theme)
    body = preprocess_md(body)
    doc = BookDoc(args.output, pagesize, theme, meta)
    story = []
    if not args.no_cover:
        story += cover_story(S, theme, meta, pagesize)
    if not args.no_toc:
        toc = TableOfContents()
        toc.levelStyles = [S["TOC1"], S["TOC2"]]
        toc.dotsMinLevel = 0
        story.append(Paragraph("目录", S["H1"]))
        story.append(toc)
        story.append(PageBreak())
    story += md_to_story(body, base_dir, S, theme, meta, img_cfg)
    doc.multiBuild(story)
    print(f"OK {args.output} theme={theme_name} pagesize={pagesize[0]:.1f}x{pagesize[1]:.1f}pt")
    if IMG_STATS["count"] or IMG_STATS["fallback"]:
        print(f"IMG recompressed={IMG_STATS['count']} fallback={IMG_STATS['fallback']} "
              f"bytes {IMG_STATS['orig_bytes']} -> {IMG_STATS['new_bytes']}")

if __name__ == "__main__":
    main()
