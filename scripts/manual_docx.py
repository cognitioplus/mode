#!/usr/bin/env python3
"""Build the Word file and the PDF of the Consolidated Manual from its master Markdown file.

  python3 scripts/manual_docx.py [--out DIR]     writes <name>.docx and <name>.pdf
Input: reference/moo/MOO_Consolidated_v2.0.md (scripts/build_manual.py). Needs python-docx, Pillow, LibreOffice, pdftotext
and the Montserrat, Poppins, Roboto and Roboto Condensed fonts.

Type: chapter titles Montserrat Bold; sections Poppins Bold; subsections Roboto Bold; body Roboto Condensed 11 pt, single
spacing; tables Roboto 10 pt with borders and a repeated header row; captions in APA order (number, then title in italics).
Colours are the City tokens of docs/design-system.md. References to tables, figures, sections, SOPs and annexes are links.
"""
from __future__ import annotations
import argparse, io, re, subprocess, sys
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / 'reference' / 'moo' / 'MOO_Consolidated_v2.0.md'
NAME = 'Ormoc_CDRRMO-EOC_Manual_of_Operations_Consolidated_Draft_2.0'
NAVY, ORANGE, INK, MUTED = RGBColor(0x0F, 0x3D, 0x66), RGBColor(0xA8, 0x4A, 0x05), RGBColor(0x13, 0x28, 0x3D), RGBColor(0x51, 0x60, 0x6E)
W, H, M = 210, 297, 22
EDITION = 'Consolidated Draft 2.0 · 28 December 2026 · For validation, not approved'


def el(tag, **a):
    e = OxmlElement(tag)
    for k, v in a.items(): e.set(qn('w:' + k), str(v))
    return e


def font(style, name, size=None, bold=None, color=None, italic=None):
    f = style.font; f.name = name
    rp = style.element.get_or_add_rPr(); rf = rp.find(qn('w:rFonts'))
    if rf is None: rf = el('w:rFonts'); rp.append(rf)
    for k in ('ascii', 'hAnsi', 'cs', 'eastAsia'): rf.set(qn('w:' + k), name)
    for k in ('asciiTheme', 'hAnsiTheme', 'cstheme', 'eastAsiaTheme'): rf.attrib.pop(qn('w:' + k), None)
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if color is not None: f.color.rgb = color


class Builder:
    def __init__(b, text, pages=None, volume=''):
        b.volume = volume; b.text, b.pages, b.bm, b.nbm, b.img, b.docpr = text, pages or {}, {}, 0, {}, 0
        b.d = Document(); b.toc = []; b.plain = {}
        b.styles(); b.collect()

    # ------------------------------------------------------------- styles
    def styles(b):
        S = b.d.styles
        n = S['Normal']; font(n, 'Roboto Condensed', 11, color=INK); n.paragraph_format.space_after = Pt(6); n.paragraph_format.line_spacing = 1.0
        n.element.get_or_add_rPr().append(el('w:lang', val='en-GB'))
        for name, fam, size, col, before, after in (('Heading 1', 'Montserrat', 22, NAVY, 0, 12), ('Heading 2', 'Poppins', 15, NAVY, 16, 6), ('Heading 3', 'Roboto', 12.5, INK, 12, 4), ('Heading 4', 'Roboto', 11, MUTED, 8, 3)):
            s = S[name]; font(s, fam, size, True, col, False); p = s.paragraph_format; p.space_before, p.space_after, p.keep_with_next, p.line_spacing = Pt(before), Pt(after), True, 1.0
        from docx.enum.style import WD_STYLE_TYPE as T
        def new(style_name, base='Normal', **k):
            s = S.add_style(style_name, T.PARAGRAPH); s.base_style = S[base]; font(s, **k); return s
        s = new('Caption Number', name='Roboto Condensed', size=11, bold=True, color=NAVY); s.paragraph_format.keep_with_next = True; s.paragraph_format.space_before = Pt(8); s.paragraph_format.space_after = Pt(0)
        s = new('Caption Title', name='Roboto Condensed', size=11, italic=True); s.paragraph_format.keep_with_next = True; s.paragraph_format.space_after = Pt(4)
        s = new('Table Note', name='Roboto Condensed', size=10, color=MUTED); s.paragraph_format.space_before = Pt(4); s.paragraph_format.space_after = Pt(10)
        s = new('Table Text', name='Roboto', size=10); s.paragraph_format.space_after = Pt(2)
        s = new('Callout', name='Roboto Condensed', size=11.5); pf = s.paragraph_format; pf.left_indent, pf.right_indent, pf.space_before, pf.space_after = Mm(4), Mm(3), Pt(6), Pt(10)
        pp = s.element.get_or_add_pPr(); bd = el('w:pBdr'); bd.append(el('w:left', val='single', sz=24, space=8, color='D66812')); pp.append(bd); pp.append(el('w:shd', val='clear', color='auto', fill='FDEBDD'))
        for i in (1, 2, 3): s = new(f'Contents {i}', name='Roboto Condensed', size=[11.5, 10.5, 10][i - 1], bold=i == 1, color=NAVY if i == 1 else INK); s.paragraph_format.left_indent = Mm((i - 1) * 6); s.paragraph_format.space_after = Pt(1); s.paragraph_format.space_before = Pt(4 if i == 1 else 0); s.paragraph_format.tab_stops.add_tab_stop(Mm(W - 2 * M), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        for nm in ('List Bullet', 'List Number', 'List Bullet 2'): font(S[nm], 'Roboto Condensed', 11); S[nm].paragraph_format.space_after = Pt(3)
        for nm in ('Header', 'Footer'): font(S[nm], 'Roboto Condensed', 9, color=MUTED)

    # ------------------------------------------------------------- targets for links
    def collect(b):
        for l in b.text.split('\n'):
            m = re.match(r'^(#{1,4}) (.+)$', l)
            if m:
                t = m[2].strip()
                for pat in (r'^(Chapter \d+)\.', r'^(\d+(?:\.\d+)+) ', r'^(SOP [A-Z0-9-]+)\.', r'^(Annex [A-O])\.', r'^([A-OI]\.\d+(?:\.\d+)?) '):
                    k = re.match(pat, t)
                    if k: b.key(k[1] if k[1][0] in 'CSA' and ' ' in k[1] else 'Section ' + k[1])
            m = re.match(r'^\*\*((?:Table|Figure) [A-Z0-9]+\.\d+)\*\*$', l)
            if m: b.key(m[1])

    def key(b, k):
        if k not in b.bm: b.bm[k] = '_m' + re.sub(r'\W', '_', k)
        return b.bm[k]

    def mark(b, p, name):
        b.nbm += 1; s, e = el('w:bookmarkStart', id=b.nbm, name=name), el('w:bookmarkEnd', id=b.nbm)
        i = 1 if p._p.pPr is not None else 0
        p._p.insert(i, s); p._p.append(e)

    # ------------------------------------------------------------- inline text
    REF = re.compile(r'(?:Tables?|Figures?) [A-Z0-9]+\.\d+|Sections? \d+(?:\.\d+)+|Section [A-OI]\.\d+(?:\.\d+)?|SOP (?:GOV|HR|\d+)-\d+|Annex [A-O]\b|Chapter \d+')

    def run(b, p, t, bold=False, italic=False, link=None, color=None, code=False):
        if not t: return
        r = p.add_run(t); r.bold = bold or None; r.italic = italic or None
        if color is not None: r.font.color.rgb = color
        if code: r.font.name = 'Roboto Condensed'
        if link:
            h = el('w:hyperlink', history='1')
            if link.startswith('http'): h.set(qn('r:id'), p.part.relate_to(link, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True))
            else: h.set(qn('w:anchor'), link)
            p._p.remove(r._r); h.append(r._r); p._p.append(h)

    def rich(b, p, s, bold=False, here=None, links=True):
        s = re.sub(r'\\([|*_>\[\]\\#-])', lambda m: {'*': '\ue000', '_': '\ue001', '|': '|', '[': '\ue002', ']': '\ue003'}.get(m[1], m[1]), s)
        un = lambda t: t.replace('\ue000', '*').replace('\ue001', '_').replace('\ue002', '[').replace('\ue003', ']')
        for i, seg in enumerate(re.split(r'<br ?/?>', s)):
            if i: p.add_run().add_break()
            for tk in re.split(r'(\*\*.+?\*\*|\ue002[MLEP]\ue003|\[[MLEP]\](?!\()|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*])|`[^`]+`|\[[^\]]+\]\(https?://[^)\s]+\)|https?://[^\s)\]>]+[^\s)\]>.,;])', seg):
                if not tk: continue
                if re.fullmatch(r'[\ue002\[][MLEP][\ue003\]]', tk): b.run(p, un(tk), True, color=ORANGE)
                elif tk.startswith('**') and tk.endswith('**') and len(tk) > 4:
                    v = tk[2:-2]
                    if re.fullmatch(r'\[[MLEP]\]', v): b.run(p, v, True, color=ORANGE)
                    else: b.refs(p, un(v), True, False, here, links)
                elif tk.startswith('`') and tk.endswith('`'): b.run(p, un(tk[1:-1]), bold, code=True)
                elif tk.startswith('[') and '](' in tk: m = re.match(r'\[(.+?)\]\((.+)\)', tk); b.run(p, un(m[1]), bold, link=m[2], color=NAVY)
                elif tk.startswith('http'): b.run(p, tk, bold, link=tk, color=NAVY)
                elif tk.startswith('*') and tk.endswith('*') and len(tk) > 2: b.refs(p, un(tk[1:-1]), bold, True, here, links)
                else: b.refs(p, un(tk), bold, False, here, links)

    def refs(b, p, t, bold, italic, here, links):
        at = 0
        if links:
            for m in b.REF.finditer(t):
                k = re.sub(r'^(Table|Figure|Section)s ', r'\1 ', m[0])
                if k in b.bm and k != here:
                    b.run(p, t[at:m.start()], bold, italic); b.run(p, m[0], bold, italic, link=b.bm[k], color=NAVY); at = m.end()
        b.run(p, t[at:], bold, italic)

    # ------------------------------------------------------------- blocks
    def para(b, s, style=None, **k):
        p = b.d.add_paragraph(style=style); b.rich(p, s, **k); return p

    def section(b, title, land=False, first=False, restart=None):
        s = b.d.sections[0] if first else b.d.add_section(WD_SECTION.NEW_PAGE)
        s.orientation = WD_ORIENT.LANDSCAPE if land else WD_ORIENT.PORTRAIT
        s.page_width, s.page_height = (Mm(H), Mm(W)) if land else (Mm(W), Mm(H))
        s.left_margin = s.right_margin = Mm(M); s.top_margin, s.bottom_margin = Mm(24), Mm(20); s.header_distance = s.footer_distance = Mm(11)
        for part in (s.header, s.footer): part.is_linked_to_previous = False
        w = (H if land else W) - 2 * M
        hp, fp = s.header.paragraphs[0], s.footer.paragraphs[0]
        for p in (hp, fp):
            for t in list(p.paragraph_format.tab_stops): pass
            pPr = p._p.get_or_add_pPr(); tabs = el('w:tabs'); tabs.append(el('w:tab', val='clear', pos=4680)); tabs.append(el('w:tab', val='clear', pos=9360)); tabs.append(el('w:tab', val='right', pos=int(w * 56.7))); pPr.append(tabs)
        hp.add_run('Ormoc City CDRRMO–EOC Manual of Operations\t' + title)
        bd = el('w:pBdr'); bd.append(el('w:bottom', val='single', sz=6, space=4, color='C9D5E0')); hp._p.get_or_add_pPr().append(bd)
        fp.add_run(EDITION + '\tPage '); b.field(fp, 'PAGE')
        for p in (hp, fp):  # schema order inside pPr: pStyle, pBdr, tabs
            pPr = p._p.pPr; bdr, tb = pPr.find(qn('w:pBdr')), pPr.find(qn('w:tabs'))
            if bdr is not None: pPr.remove(bdr); tb.addprevious(bdr)
        b.title, b.land = title, land
        return s

    def field(b, p, code, cached='1', **k):
        for t in ('begin', None, 'separate', 'txt', 'end'):
            r = p.add_run()
            if t is None: i = el('w:instrText'); i.set(qn('xml:space'), 'preserve'); i.text = f' {code} '; r._r.append(i)
            elif t == 'txt': r.text = cached
            else: r._r.append(el('w:fldChar', fldCharType=t))

    def heading(b, lvl, t):
        p = b.d.add_paragraph(style=f'Heading {lvl}'); b.rich(p, t, links=False)
        nm = None
        for pat in (r'^(Chapter \d+)\.', r'^(\d+(?:\.\d+)+) ', r'^(SOP [A-Z0-9-]+)\.', r'^(Annex [A-O])\.', r'^([A-OI]\.\d+(?:\.\d+)?) '):
            k = re.match(pat, t)
            if k: nm = b.bm[k[1] if k[1][0] in 'CSA' and ' ' in k[1] else 'Section ' + k[1]]; break
        if not nm: nm = f'_h{len(b.toc)}'
        b.mark(p, nm); b.toc.append((lvl, re.sub(r'\*', '', t), nm))
        return p

    def fit(b, ws, rows):
        """Widen a column whose longest word would break, at the cost of the widest column."""
        from PIL import ImageFont
        if not hasattr(b, 'hf'):
            path = subprocess.run(['fc-match', '-f', '%{file}', 'Roboto'], capture_output=True, text=True).stdout
            b.hf = ImageFont.truetype(path, 100)
        words = lambda s: (x for x in re.split(r'[\s/–—-]|<br>', re.sub(r'\*\*|https?://\S+|`[^`]+`', '', s)) if x)
        wid = lambda x, k: int(b.hf.getlength(x) / 100 * 10 * 20 * k) + 185
        for j in range(len(ws)):
            need = max([wid(x, 1.07) for x in words(rows[0][j])] + [wid(x, 1.02) for r in rows[1:] for x in words(r[j])] + [0])
            need = min(need, int(sum(ws) * .3))
            if ws[j] < need:
                k = max(range(len(ws)), key=lambda i: ws[i]); ws[k] -= need - ws[j]; ws[j] = need
        return ws

    def shade(b, c, fill): c._tc.get_or_add_tcPr().append(el('w:shd', val='clear', color='auto', fill=fill))

    def table(b, rows, widths, kind, label):
        n = len(widths); tw = (H if b.land else W) - 2 * M
        t = b.d.add_table(rows=len(rows), cols=n); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        pr = t._tbl.tblPr
        for tag in ('w:tblBorders', 'w:tblCellMar', 'w:tblLayout', 'w:tblW'):
            x = pr.find(qn(tag))
            if x is not None: pr.remove(x)
        tot = int(tw * 56.7); pr.append(el('w:tblW', w=tot, type='dxa'))
        bd = el('w:tblBorders')
        for k in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'): bd.append(el('w:' + k, val='single', sz=4, space=0, color='9FB3C6'))
        pr.append(bd); pr.append(el('w:tblLayout', type='fixed'))
        mar = el('w:tblCellMar')
        for k, v in (('top', 45), ('left', 85), ('bottom', 45), ('right', 85)): mar.append(el('w:' + k, w=v, type='dxa'))
        pr.append(mar); look = pr.find(qn('w:tblLook'))
        if look is not None: pr.remove(look); pr.append(look)
        pr.append(el('w:tblCaption', val=label[:250]))
        ws = b.fit([round(tot * w / 100) for w in widths], rows)
        for g, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), ws): g.set(qn('w:w'), str(w))
        for i, (tr, row) in enumerate(zip(t._tbl.tr_lst, rows)):
            trp = tr.get_or_add_trPr(); trp.append(el('w:cantSplit'))
            if i == 0: trp.append(el('w:tblHeader'))
            for j, (tc, txt) in enumerate(zip(tr.tc_lst, row)):
                tcp = tc.get_or_add_tcPr(); x = tcp.find(qn('w:tcW'))
                if x is None: x = el('w:tcW'); tcp.insert(0, x)
                x.set(qn('w:w'), str(ws[j])); x.set(qn('w:type'), 'dxa')
                fill = '0F3D66' if i == 0 else ('EEF5FB' if j == 0 and n > 1 else None)
                if fill: tcp.append(el('w:shd', val='clear', color='auto', fill=fill))
                from docx.text.paragraph import Paragraph
                p = Paragraph(tc.p_lst[0], t._parent); p.style = b.d.styles['Table Text']
                if i == 0:
                    p.paragraph_format.keep_with_next = True
                    r = p.add_run(re.sub(r'\*\*|<br>', lambda m: ' ' if m[0] == '<br>' else '', txt).replace('\\|', '|')); r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255)
                else:
                    b.rich(p, txt, bold=(kind == 'sop' and j == 0))
                    if kind in ('sop', 'steps') and i == 1: p.paragraph_format.keep_with_next = True
        sp = b.d.add_paragraph(); sp.paragraph_format.space_after = Pt(4 if kind in ('sop', 'steps') else 6); sp.paragraph_format.line_spacing = Pt(4); 
        return t

    def figure(b, alt, src):
        p = b.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(4)
        im = Image.open(ROOT / 'public' / src.lstrip('/')).convert('RGB')
        if im.width > 1700: im = im.resize((1700, round(im.height * 1700 / im.width)), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, 'PNG' if 'v20' in src else 'JPEG', **({} if 'v20' in src else dict(quality=86)))
        if buf.tell() > 400_000: buf = io.BytesIO(); im.save(buf, 'JPEG', quality=88)
        buf.seek(0); w = W - 2 * M; h = w * im.height / im.width
        if h > 190: w, h = 190 * im.width / im.height, 190
        p.add_run().add_picture(buf, width=Mm(w))
        dp = p._p.find('.//' + qn('wp:docPr')); dp.set('descr', alt); dp.set('name', 'Figure')
        return p

    def cover(b):
        s = b.section('', first=True)
        for part in (s.header, s.footer):
            for r in list(part.paragraphs[0].runs): r._r.getparent().remove(r._r)
            x = part.paragraphs[0]._p.pPr.find(qn('w:pBdr'))
            if x is not None: x.getparent().remove(x)
        p = b.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(36)
        for f in ('ormoc-city-seal-512.webp', 'cdrrmo-seal-512.webp'):
            im = Image.open(ROOT / 'public' / 'brand' / f).convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); bu = io.BytesIO(); bg.convert('RGB').save(bu, 'PNG'); bu.seek(0)
            p.add_run().add_picture(bu, width=Mm(36)); p.add_run('      ' if f.startswith('ormoc') else '')
        for d_, alt in zip(p._p.findall('.//' + qn('wp:docPr')), ('Seal of the City of Ormoc', 'Seal of the Ormoc City CDRRMO')): d_.set('descr', alt)
        def c(t, fam, size, col, bold=True, before=0, after=6):
            p = b.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(before), Pt(after)
            r = p.add_run(t); r.bold = bold; r.font.size = Pt(size); r.font.color.rgb = col; r.font.name = fam; r._r.rPr.rFonts.set(qn('w:hAnsi'), fam); r._r.rPr.rFonts.set(qn('w:cs'), fam); return p
        c('CITY GOVERNMENT OF ORMOC', 'Poppins', 13, MUTED, True, 20, 34)
        c('Consolidated Manual of Operations', 'Montserrat', 32, NAVY, True, 0, 10)
        c('City Disaster Risk Reduction and Management Office', 'Poppins', 16, INK, True, 8, 0); c('and Emergency Operations Center', 'Poppins', 16, INK, True, 0, 40)
        if b.volume: c(b.volume, 'Poppins', 13, NAVY, True, 0, 8)
        p = c('Consolidated Draft 2.0', 'Poppins', 15, ORANGE, True, 10, 2)
        c('28 December 2026', 'Poppins', 12, INK, False, 0, 26)
        c('For institutional review and validation. No part is approved City policy until it is adopted through the proper instrument.', 'Roboto Condensed', 12, MUTED, False, 0, 90)
        c('Prepared by Alvin M. Silva, lead assessor and consultant (ASilva Innovations / Cognitio Plus), with the CDRRMO', 'Roboto Condensed', 11, MUTED, False, 0, 0)

    def contents(b):
        """Contents as a real TOC field whose stored result carries links and page numbers (from the last PDF)."""
        p = b.d.add_paragraph(style='Heading 1'); p.add_run('Contents'); b.tocp = p

    def fill_toc(b):
        ents = [(l, t, n) for l, t, n in b.toc if (l == 1 or (l == 2 and not re.match(r'^[ABCDHJ-O]\.\d', t)) or t.startswith('SOP ')) and t != 'Contents']
        prev = b.tocp._p; body = []
        for l, t, n in ents:
            p = b.d.add_paragraph(style=f'Contents {1 if l == 1 else 2 if l == 2 else 3}')
            h = el('w:hyperlink', anchor=n, history='1'); r = p.add_run(t + '\t'); p._p.remove(r._r); h.append(r._r); p._p.append(h)
            k = len(p._p); b.field(p, f'PAGEREF {n} \\h', str(b.pages.get(n, '')))
            for r in list(p._p)[k:]: h.append(r)
            body.append(p._p)
        first, last = body[0], body[-1]
        mk = lambda t: (lambda r: (r.append(el('w:fldChar', fldCharType=t)), r)[1])(el('w:r'))
        ins = el('w:r'); it = el('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' TOC \\o "1-2" \\h \\z \\u '; ins.append(it)
        at = list(first).index(first.find(qn('w:hyperlink')))
        for i, x in enumerate((mk('begin'), ins, mk('separate'))): first.insert(at + i, x)
        last.append(mk('end'))
        for x in body: prev.addnext(x); prev = x

    # ------------------------------------------------------------- main loop
    def build(b):
        L = b.text.split('\n'); i = 0; b.cover(); numid = None; w = None; label = ''
        started = False
        while i < len(L):
            l = L[i]
            if not l.strip(): i += 1; continue
            m = re.match(r'^(#{1,4}) (.+)$', l)
            if m:
                lvl, t = len(m[1]), m[2].strip()
                if lvl == 1:
                    if not started: b.section('Contents'); b.contents(); started = True
                    b.section(re.sub(r'^(Chapter \d+|Annex [A-O])\. ', r'\1 · ', t) if len(t) < 64 else re.match(r'^(Chapter \d+|Annex [A-O])?', t)[0] + ' · ' + t.split('. ', 1)[-1][:52].rsplit(' ', 1)[0] + '…')
                b.heading(lvl, t); i += 1; continue
            m = re.match(r'^<!-- table (\S+) w=([\d,]+)( \w+)? -->$', l)
            if m: w = [int(x) for x in m[2].split(',')]; kind = (m[3] or '').strip(); name = m[1]; i += 1; continue
            if l.startswith('|'):
                rows = []
                while i < len(L) and L[i].startswith('|'): rows.append([c.strip() for c in re.split(r'(?<!\\)\|', L[i].strip()[1:-1])]); i += 1
                rows = [r for r in rows if not all(re.fullmatch(r':?-+:?', c) for c in r)]
                if not w or len(w) != len(rows[0]): sys.exit(f'Table without widths near: {rows[0]}')
                b.table(rows, w, kind, label or name); w = None
                if kind == 'landscape': b.section(b.title)
                continue
            m = re.match(r'^\*\*((Table|Figure) [A-Z0-9]+\.\d+)\*\*$', l)
            if m:
                j = i + 1
                while not L[j].strip(): j += 1
                ttl = re.match(r'^\*(.+)\*$', L[j])[1]; label = f'{m[1]}. {ttl}'
                k = j + 1
                while not L[k].strip(): k += 1
                if ' landscape -->' in L[k]: b.section(b.title, land=True)
                p = b.d.add_paragraph(m[1], style='Caption Number'); b.mark(p, b.bm[m[1]]); b.para(ttl, 'Caption Title', links=False); i = j + 1; continue
            m = re.match(r'^!\[(.*)\]\((\S+)\)$', l)
            if m: b.figure(m[1], m[2]); i += 1; continue
            if l.startswith('*Note.*'): b.para(l, 'Table Note'); i += 1; continue
            if l.startswith('>'):
                s = []
                while i < len(L) and L[i].startswith('>'): s.append(L[i].lstrip('> ').strip()); i += 1
                b.para(' '.join(x for x in s if x), 'Callout'); continue
            m = re.match(r'^(\s*)([-*]|\d+[.)]) +(.+)$', l)
            if m:
                first = True
                while i < len(L):
                    if not L[i].strip():
                        if i + 1 < len(L) and re.match(r'^\s*([-*]|\d+[.)]) +', L[i + 1]): i += 1; continue
                        break
                    m = re.match(r'^(\s*)([-*]|\d+[.)]) +(.+)$', L[i])
                    if not m: break
                    num = m[2][0].isdigit(); deep = len(m[1]) >= 2
                    p = b.para(m[3], 'List Number' if num else 'List Bullet 2' if deep else 'List Bullet')
                    if num:
                        if first: numid = b.restart()
                        pp = p._p.get_or_add_pPr(); np = el('w:numPr'); np.append(el('w:ilvl', val=0)); np.append(el('w:numId', val=numid)); pp.append(np)
                        st = pp.find(qn('w:pStyle')); pp.remove(np); st.addnext(np)
                    first = False; i += 1
                p.paragraph_format.space_after = Pt(8)
                continue
            s = [l.strip()]; i += 1
            while i < len(L) and L[i].strip() and not re.match(r'^(#|\||>|!\[|<!--|\s*[-*] |\s*\d+[.)] |\*\*(Table|Figure) |\*Note)', L[i]): s.append(L[i].strip()); i += 1
            b.para(' '.join(s))
        b.fill_toc()
        cp = b.d.core_properties; cp.title = 'Ormoc City CDRRMO–EOC Consolidated Manual of Operations, Consolidated Draft 2.0'; cp.author = 'Alvin M. Silva, with the Ormoc City CDRRMO'; cp.subject = 'Manual of Operations of the City Disaster Risk Reduction and Management Office and the Emergency Operations Center'; cp.keywords = 'Ormoc City; CDRRMO; EOC; DRRM; manual of operations; SOP'; cp.comments = 'Consolidated Draft 2.0, 28 December 2026. For validation; not approved.'; cp.language = 'en-GB'; cp.version = '2.0'
        # Word otherwise fills missing glyph spacing with its own compatibility layout.
        return b.d

    def restart(b):
        """A new numbered list that starts at 1."""
        num = b.d.part.numbering_part.element
        style = b.d.styles['List Number'].element.pPr.numPr.numId.val
        abs_ = next(n for n in num.findall(qn('w:num')) if n.get(qn('w:numId')) == str(style)).find(qn('w:abstractNumId')).get(qn('w:val'))
        nid = max(int(n.get(qn('w:numId'))) for n in num.findall(qn('w:num'))) + 1
        n = el('w:num', numId=nid); n.append(el('w:abstractNumId', val=abs_)); o = el('w:lvlOverride', ilvl=0); o.append(el('w:startOverride', val=1)); n.append(o); num.append(n)
        return nid


def pdf(docx, out):
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf:writer_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"true"},"ExportBookmarks":{"type":"boolean","value":"true"},"SelectPdfVersion":{"type":"long","value":"17"},"Quality":{"type":"long","value":"88"},"ReduceImageResolution":{"type":"boolean","value":"false"}}', '--outdir', str(out), str(docx)], check=True, capture_output=True, timeout=900)


def page_numbers(path, toc):
    """Page of each heading, from the PDF's link targets."""
    import pypdf
    r = pypdf.PdfReader(str(path)); pages = {}
    heads = [(t, n) for _, t, n in toc]
    flat = []
    def walk(o):
        for x in o:
            if isinstance(x, list): walk(x)
            else: flat.append((re.sub(r'\s+', ' ', x.title).strip(), r.get_destination_page_number(x) + 1))
    walk(r.outline); i = 0
    for t, n in heads:
        for j in range(i, len(flat)):
            if flat[j][0] == re.sub(r'\s+', ' ', t).strip(): pages[n] = flat[j][1]; i = j + 1; break
    return pages, len(r.pages)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(ROOT / 'dist-manual'))
    ap.add_argument('--volumes', action='store_true', help='also build two Word files for Google Docs, which takes at most 1.02 million characters a document'); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); text = MASTER.read_text(encoding='utf-8'); d = out / f'{NAME}.docx'
    pages = {}
    for i in range(2):
        b = Builder(text, pages); b.build().save(d); pdf(d, out); new, n = page_numbers(out / f'{NAME}.pdf', b.toc)
        if new == pages: break
        pages = new
    if a.volumes:
        cut = text.index('\n# SOP Compendium')
        for nm, label, part in (('Volume_1_Chapters', 'Volume 1: Chapters 1 to 10', text[:cut]), ('Volume_2_SOPs_and_Annexes', 'Volume 2: SOP Compendium and Annexes', text[cut:])):
            v = Builder(part, {}, label); v.build(); f = out / f'{NAME}_{nm}.docx'; v.d.save(f); pdf(f, out); pg, k = page_numbers(f.with_suffix('.pdf'), v.toc)
            Builder(part, pg, label).build().save(f); f.with_suffix('.pdf').unlink(); print(f'{f.name}: {k} pages, {f.stat().st_size / 1e6:.1f} MB')
    missing = [t for _, t, k in b.toc if k not in pages]
    print(f'{n} pages; {d.stat().st_size / 1e6:.1f} MB docx; {(out / f"{NAME}.pdf").stat().st_size / 1e6:.1f} MB pdf; headings without page: {len(missing)} {missing[:5]}')


if __name__ == '__main__':
    main()
