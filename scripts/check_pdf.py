#!/usr/bin/env python3
"""check_pdf.py — PDF 验收核查（auditor 口径，只报实测数字）。

用法: python3 check_pdf.py <pdf> [--expect-pagesize A5] [--chapters 标题1,标题2,...]
输出: 页数、页尺寸(pt 与 mm)、文件字节数、大纲条目数、链接注释数、
      pdfimages 图片对象数、每章标题在正文出现的页码（--chapters 时）。
依赖: pypdf、poppler-utils(pdfinfo/pdfimages/pdftotext)。
"""
import argparse, os, re, subprocess, sys
for _p in (os.environ.get("EBOOK_PYLIBS"),):
    if _p and _p not in sys.path: sys.path.insert(0, _p)
from pypdf import PdfReader

SIZES = {"A5": (419.53, 595.28), "A4": (595.28, 841.89), "LETTER": (612, 792)}

def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout

def outline_count(items):
    n = 0
    for it in items:
        n += outline_count(it) if isinstance(it, list) else 1
    return n

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--expect-pagesize", default=None)
    ap.add_argument("--chapters", default=None, help="逗号分隔的章标题，逐个查首次出现页")
    args = ap.parse_args()
    r = PdfReader(args.pdf)
    box = r.pages[0].mediabox
    w, h = float(box.width), float(box.height)
    print(f"pages={len(r.pages)}")
    print(f"page_size_pt={w:.2f}x{h:.2f}  page_size_mm={w/72*25.4:.1f}x{h/72*25.4:.1f}")
    import os
    print(f"bytes={os.path.getsize(args.pdf)}")
    try:
        print(f"outline_entries={outline_count(r.outline)}")
    except Exception as e:
        print(f"outline_entries=ERR {e}")
    links = 0
    for p in r.pages:
        annots = p.get("/Annots")
        if annots:
            for a in annots:
                if a.get_object().get("/Subtype") == "/Link":
                    links += 1
    print(f"link_annots={links}")
    out = sh(f"pdfimages -list '{args.pdf}' 2>/dev/null | tail -n +3 | wc -l")
    print(f"image_objects={out.strip()}")
    if args.expect_pagesize:
        ew, eh = SIZES[args.expect_pagesize.upper()]
        ok = abs(w - ew) < 1.5 and abs(h - eh) < 1.5
        print(f"pagesize_match_{args.expect_pagesize}={'YES' if ok else 'NO'}")
    if args.chapters:
        for title in args.chapters.split(","):
            title = title.strip()
            found = None
            for pno in range(1, len(r.pages) + 1):
                txt = sh(f"pdftotext -f {pno} -l {pno} '{args.pdf}' - 2>/dev/null")
                if title in txt:
                    found = pno; break
            print(f"chapter[{title}] first_page={found}")

if __name__ == "__main__":
    main()
