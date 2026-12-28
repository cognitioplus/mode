#!/usr/bin/env python3
"""Assemble the Consolidated Manual (Draft 2.0 onward) from its source parts into one master file.

Source : reference/moo/v2.0-source/   chapters, front text and annexes in Markdown with [[TABLE …]] / [[FIGURE …]]
                                      tokens, plus sops.json, trace.json, references.json and registers.json
Output : reference/moo/MOO_Consolidated_v2.0.md        the master file (Markdown, numbered, images at /library/…)
         reference/moo/consolidated-v2.0/*.md          the same text, one file per Library document
         reference/moo/v2.0-source/build_index.json    tables, figures and SOPs with their numbers

Tables and figures are numbered here, by part (FM, 0 for the Introduction, 1–10, A–O), and {{T:key}} / {{F:key}} references are resolved,
so nobody renumbers by hand. The script stops on an unknown key, an unused table or a missing figure file.
Then run scripts/manual_docx.py for the Word file and the PDF.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'reference' / 'moo' / 'v2.0-source'
OUT = ROOT / 'reference' / 'moo' / 'consolidated-v2.0'
MASTER = ROOT / 'reference' / 'moo' / 'MOO_Consolidated_v2.0.md'
LIB = ROOT / 'public' / 'library'
FIG_DIRS = ['moo-consolidated-v20', 'moo-consolidated']
load = lambda n: json.loads((SRC / n).read_text(encoding='utf-8'))
cell = lambda s: re.sub(r'\s+', ' ', str(s)).strip().replace('|', '\\|')

GROUPS = [('gov', 'Governance and Handover Procedures (GOV)', 'Chapters 1 and 2'), ('hr', 'Human Resource Procedures (HR)', 'Chapter 2'),
          (3, 'Risk Intelligence and Planning Procedures (3-01 to 3-09)', 'Chapter 3'), (4, 'Warning, EOC and Response Procedures (4-01 to 4-10)', 'Chapter 4'),
          (5, 'Recovery Procedures (5-01 to 5-08)', 'Chapter 5'), (6, 'Finance and Resource Procedures (6-01 to 6-12)', 'Chapter 6'),
          (7, 'Monitoring and Improvement Procedures (7-01 to 7-09)', 'Chapter 7'), (8, 'Partnership Procedures (8-01 to 8-08)', 'Chapter 8'),
          (9, 'Awareness and Capacity Procedures (9-01 to 9-09)', 'Chapter 9'), (10, 'Sustainability Procedures (10-01 to 10-07)', 'Chapter 10')]


def group_of(s):
    return 'gov' if s['id'].startswith('GOV') else 'hr' if s['id'].startswith('HR') else int(s['id'].split('-')[0])


def sop_md(s, heading='###'):
    rows1 = [('1', 'Identifier', f"SOP {s['id']}" + (f". MODE template: {s['mode']}" if s.get('mode') else '')), ('2', 'Purpose', s['purpose']), ('3', 'Scope', s['scope']),
             ('4', 'Authority and References', s['authority'] + (f"<br>Read with: {s['crossrefs']}" if s.get('crossrefs') else '')), ('5', 'Responsible Office or Position', s['owner']),
             ('6', 'Trigger', s['trigger']), ('7', 'Inputs and Resources', s['inputs'])]
    rows2 = [('9', 'Decision and Escalation Points', s['decision']), ('10', 'Required Documentation', s['records']), ('11', 'Outputs and Reporting', s['outputs']),
             ('12', 'Monitoring and Review', s['monitoring'] + (f"<br>IAT v1.7 indicators: {s['indicators']}" if s.get('indicators') else '') + (f"<br>Standing: {s['standing']}" if s.get('standing') else ''))]
    t = lambda k, rows: f"<!-- table sop-{s['id'].lower()}-{k} w=25,75 sop -->\n| Element | Entry |\n|--|--|\n" + '\n'.join(f'| {a}. {b} | {cell(c)} |' for a, b, c in rows)
    full = any(x['actor'] for x in s['steps'])
    if full:
        st = f"<!-- table sop-{s['id'].lower()}-steps w=14,15,32,16,23 steps -->\n| 8. Step | Who | Action and Decision Rule | Record or Output | Time, Control, Escalation |\n|--|--|--|--|--|\n"
        st += '\n'.join('| ' + ' | '.join(cell(c) for c in (f"{i}. {x['step']}", x['actor'], x['action'] + (f"<br>**Decision:** {x['decision']}" if x['decision'] else ''), x['out'],
                        '<br>'.join(f'**{k}:** {v}' for k, v in (('Time', x['time']), ('Control', x['control']), ('Escalate', x['escalate'])) if v))) + ' |' for i, x in enumerate(s['steps'], 1))
    else:
        st = f"<!-- table sop-{s['id'].lower()}-steps w=22,51,27 steps -->\n| 8. Step | Action and Decision Rule | Record or Output |\n|--|--|--|\n"
        st += '\n'.join(f"| {i}. {cell(x['step'])} | {cell(x['action'])} | {cell(x['out'])} |" for i, x in enumerate(s['steps'], 1))
    return f"{heading} SOP {s['id']}. {s['title']}\n\n{t('a', rows1)}\n\n{st}\n\n{t('b', rows2)}\n"


def number(parts):
    """parts: [(code, text)] → numbered text. Two passes: collect keys, then replace."""
    idx, order = {}, []
    for code, text in parts:
        nt = nf = 0
        for m in re.finditer(r'^\[\[(TABLE|FIGURE) ([^|]+?) \| (.+)\]\]$', text, re.M):
            k = m[2].strip()
            if k in idx: sys.exit(f'Duplicate key {k}')
            f = [x.strip() for x in m[3].split(' | ')]
            if m[1] == 'TABLE':
                nt += 1; idx[k] = dict(kind='T', no=f'{code}.{nt}', part=code, title=f[0], widths=f[1], land=len(f) > 2)
            else:
                nf += 1; file = re.sub(r'\.png$', '.webp', f[0])
                d = next((d for d in FIG_DIRS if (LIB / d / file).exists()), None)
                if not d: sys.exit(f'Missing figure {file}')
                idx[k] = dict(kind='F', no=f'{code}.{nf}', part=code, title=f[1], alt=f[2], src=f'/library/{d}/{file}')
            order.append(k)
    used = set()
    def ref(m):
        k = m[2]
        if k not in idx: sys.exit(f'Unknown reference {k}')
        used.add(k); return ('Table ' if idx[k]['kind'] == 'T' else 'Figure ') + idx[k]['no']
    def tok(m):
        k = m[2].strip(); e = idx[k]
        if e['kind'] == 'T':
            return f"**Table {e['no']}**\n\n*{e['title']}*\n\n<!-- table {k} w={e['widths']}{' landscape' if e['land'] else ''} -->"
        return f"**Figure {e['no']}**\n\n*{e['title']}*\n\n![{e['alt']}]({e['src']})"
    res = []
    for code, text in parts:
        text = re.sub(r'\{\{([TF]):([^}]+)\}\}', ref, text)
        text = re.sub(r'^\[\[(TABLE|FIGURE) ([^|]+?) \| (.+)\]\]\n*', lambda m: tok(m) + ('\n' if m[1] == 'TABLE' else '\n\n'), text, flags=re.M)
        text = re.sub(r'\n*^\[\[NOTE (.+)\]\]$', r'\n\n*Note.* \1\n', text, flags=re.M)
        if '[[' in text or '{{' in text: sys.exit('Unresolved token in part ' + code + ': ' + re.search(r'.{0,60}(\[\[|\{\{).{0,60}', text)[0])
        res.append((code, re.sub(r'\n{3,}', '\n\n', text).strip() + '\n'))
    unused = [k for k in order if k not in used and not k.endswith('-glance') and not k.startswith('fm-')]
    if unused: print('Not referred to in the text:', unused)
    return res, idx, order


def main():
    sops = load('sops.json')
    parts = [('FM', (SRC / '00_front_matter.md').read_text(encoding='utf-8')), ('0', (SRC / '01_front_text.md').read_text(encoding='utf-8'))]
    parts += [(str(n), (SRC / f'ch{n:02d}.md').read_text(encoding='utf-8')) for n in range(1, 11)]
    comp = (SRC / 'sop_intro.md').read_text(encoding='utf-8').rstrip() + '\n'
    for g, title, ch in GROUPS:
        comp += f'\n## {title}\n\nPolicy, roles and criteria: {ch}.\n\n' + '\n'.join(sop_md(s) for s in sops if group_of(s) == g)
    parts.append(('S', comp))
    parts += [(p.stem[-1], p.read_text(encoding='utf-8')) for p in sorted(SRC.glob('annex_?.md'))]
    res, idx, order = number(parts)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob('*.md'): old.unlink()
    names = {'FM': '00_Front_Matter', '0': '01_Introduction', 'S': '20_SOP_Compendium'}
    for code, text in res:
        n = names.get(code) or (f'{int(code) + 1:02d}_Chapter_{code}' if code.isdigit() else f'3{ord(code) - 65:02d}_Annex_{code}')
        (OUT / f'{n}.md').write_text(text, encoding='utf-8')
    MASTER.write_text('\n'.join(t for _, t in res), encoding='utf-8')
    (SRC / 'build_index.json').write_text(json.dumps(dict(order=order, items=idx, sops=[s['id'] for s in sops]), indent=1, ensure_ascii=False), encoding='utf-8')
    tw = sum(len(re.sub(r'<!--.*?-->|!\[.*?\]\(.*?\)|[|*#]|--+', ' ', t).split()) for _, t in res)
    print(f'{MASTER.name}: {MASTER.stat().st_size // 1024} KB, {tw:,} words, {sum(v["kind"] == "T" for v in idx.values())} numbered tables, {sum(v["kind"] == "F" for v in idx.values())} figures, {len(sops)} SOPs')


if __name__ == '__main__':
    main()
