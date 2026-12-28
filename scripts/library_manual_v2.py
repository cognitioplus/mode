#!/usr/bin/env python3
"""Consolidated Draft 2.0 of the Manual in the Library (1.38.0).

Reads   reference/moo/consolidated-v2.0/*.md and reference/moo/v2.0-source/sops.json
Writes  supabase/seed/parts/43?_manual_v2.sql      new documents and draft versions, for the database
        src/data/reference.json                    the same text for first launch and offline use
        supabase/admin/retire_draft1_sections.sql  optional: set the replaced Draft 1.0 sections aside

Every version is a DRAFT beside the versions already in the Library. No text is approved, edited or deleted;
only the one-line summary of each chapter is refreshed.
Chapters 1-10 and the Introduction get a new version. Each SOP and each Annex A-O is a document of its own, so a
phone opens one procedure and not a 450 KB page. Ids are fixed (uuid5), so every part can be run again.

Usage: python3 scripts/build_manual.py && python3 scripts/library_manual_v2.py
scripts/generate_seed.py calls main() at its end, because it rewrites reference.json from the workbooks.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_seed import HEADER, ROOT, _pack, uid, upsert_chunks, version_statements  # noqa: E402

LABEL = 'Consolidated Draft 2.0'
NOTE = 'Full rewrite, 28 December 2026: three-unit CDRRMO, EOC under NDRRMC Memorandum No. 131, s. 2018. For validation, not approved.'
BUILT = '2026-12-28T14:00:00+00:00'  # offline copy only; the database stamps its own time
SRC = ROOT / 'reference' / 'moo' / 'consolidated-v2.0'
REF = ROOT / 'src' / 'data' / 'reference.json'
PARTS = ROOT / 'supabase' / 'seed' / 'parts'
RETIRE = ROOT / 'supabase' / 'admin' / 'retire_draft1_sections.sql'
DOC_COLS = ['id', 'manual', 'kind', 'code', 'title', 'parent_id', 'summary', 'status', 'sort', 'area_no',
            'chapter_no', 'aliases', 'also_areas']


def read(name):
    return (SRC / name).read_text(encoding='utf-8').strip() + '\n'


def link_first(body, self_code, ids):
    """Link the first plain mention of each SOP and annex to its Library page. Headings, table markers, images,
    existing links and code are left alone."""
    seen = {self_code}
    skip = re.compile(r'^(#|<!--)')
    token = re.compile(r'!?\[[^\]]*\]\([^)]*\)|`[^`]*`|\b(SOP (?:GOV|HR|\d{1,2})-\d{2}|Annex [A-O])\b(?!-)')

    def sub(m):
        c = m[1]
        if not c or c in seen or c not in ids:
            return m[0]
        seen.add(c)
        return f'[{c}](/library/doc/{ids[c]})'
    return '\n'.join(l if skip.match(l) else token.sub(sub, l) for l in body.split('\n'))


def build(ref):
    docs = {d['id']: d for d in ref['moo_documents']}
    chapter = {n: docs[uid('doc', f'MOO Ch.{n}')] for n in range(1, 11)}
    intro = docs[uid('doc', 'MOO Ch.0')]
    sops = json.loads((ROOT / 'reference' / 'moo' / 'v2.0-source' / 'sops.json').read_text(encoding='utf-8'))
    ids = {f'SOP {s["id"]}': uid('doc', f'SOP {s["id"]}') for s in sops}
    ids.update({f'Annex {c}': uid('doc', f'MOO Annex {c}') for c in 'ABCDEFGHIJKLMNO'})
    known = {i['id'] for i in ref['indicators']}
    new_docs, links, versions = [], [], []

    def version(doc_id, code, body):
        versions.append(dict(id=uid('docver', code, LABEL), document_id=doc_id, label=LABEL,
                             body_md=link_first(body, code, ids), change_note=NOTE, status='draft'))

    def document(code, key, kind, title, parent, summary, sort, area, chapter_no, aliases=()):
        did = uid('doc', key)
        new_docs.append(dict(id=did, manual='MOO', kind=kind, code=code, title=title, parent_id=parent, summary=summary,
                             status='draft', sort=sort, current_version_id=None, area_no=area, chapter_no=chapter_no,
                             aliases=list(aliases), also_areas=[]))
        return did

    # 1. Introduction (with document control) and Chapters 1-10: a new version of the documents already there.
    version(intro['id'], 'Introduction', read('01_Introduction.md') + '\n' + read('00_Front_Matter.md'))
    for n, d in chapter.items():
        version(d['id'], f'Chapter {n}', read(f'{n + 1:02d}_Chapter_{n}.md'))

    # 2. SOPs: the compendium cut at its "### SOP" headings.
    comp = read('20_SOP_Compendium.md')
    cut = list(re.finditer(r'^### SOP ((?:GOV|HR|\d{1,2})-\d{2})\. (.+)$', comp, re.M))
    assert [m[1] for m in cut] == [s['id'] for s in sops], 'the compendium and sops.json list different SOPs'
    for i, (m, s) in enumerate(zip(cut, sops)):
        end = cut[i + 1].start() if i + 1 < len(cut) else len(comp)
        body = comp[m.end():end]
        body = re.split(r'^## ', body, maxsplit=1, flags=re.M)[0]  # the next group heading is not part of this SOP
        code, ch = f'SOP {s["id"]}', chapter[s['chapter']]
        assert '| 12. Monitoring and Review |' in body, code
        inds = [x for x in dict.fromkeys(re.findall(r'\b[ABC]\d{1,2}\.\d{1,2}\b', s['indicators'])) if x in known]
        did = document(code, code, 'sop', s['title'], ch['id'],
                       f'Chapter {s["chapter"]} procedure ({LABEL}). {len(inds)} IAT indicator(s) linked.',
                       200 + i, ch['area_no'], s['chapter'])
        links += [dict(document_id=did, indicator_id=x) for x in inds]
        version(did, code, f'# {code}. {m[2]}\n' + body)

    # 3. SOP index, then Annexes A-O, under the Introduction because they serve the whole Manual.
    head = comp[:re.search(r'^## ', comp, re.M).start()].strip()
    rows, group = [], None
    for s in sops:
        if s['chapter'] != group:
            group = s['chapter']
            rows += ['', f'## Chapter {group}. {chapter[group]["title"]}', '', '| SOP | Title |', '|--|--|']
        code = f'SOP {s["id"]}'
        rows.append(f'| [{code}](/library/doc/{ids[code]}) | {s["title"]} |')
    did = document('SOP Compendium', 'MOO SOP Compendium', 'annex', f'All {len(sops)} Standard Operating Procedures',
                   intro['id'], f'How to read the procedures, and a link to each one ({LABEL}).', 300, 1, None)
    version(did, 'SOP Compendium', head + '\n' + '\n'.join(rows) + '\n')
    for i, c in enumerate('ABCDEFGHIJKLMNO'):
        body = read(f'{300 + i}_Annex_{c}.md')
        title = re.match(rf'# Annex {c}\. (.+)', body)[1].strip()
        did = document(f'Annex {c}', f'MOO Annex {c}', 'annex', title, intro['id'],
                       f'Annex of the whole Manual ({LABEL}).', 301 + i, 1, None, [f'MOO Annex {c}'])
        version(did, f'Annex {c}', body)

    # 4. The one-line summary of each chapter counts the SOPs now under it.
    for n, d in chapter.items():
        k = sum(1 for s in sops if s['chapter'] == n)
        d['summary'] = f'Area {d["area_no"]}. {LABEL}, with {k} SOP(s).'

    assert len({v['id'] for v in versions}) == len(versions) == 11 + len(sops) + 16
    codes = {d['code']: d['id'] for d in docs.values()}
    assert all(codes.get(d['code'], d['id']) == d['id'] for d in new_docs), 'a code is already used by another document'
    return new_docs, links, versions


def write_parts(new_docs, links, versions, chapters):
    doc_sql = upsert_chunks('moo_documents', new_docs, 'id', cols=DOC_COLS,
                            cast={'id': '::uuid', 'parent_id': '::uuid', 'also_areas': '::smallint[]'}, keep=('status',))
    link_sql = upsert_chunks('moo_document_indicators', links, ['document_id', 'indicator_id'], cast={'document_id': '::uuid'})
    sum_sql = [(1, "update public.moo_documents d set summary = v.s from (values\n"
                + ',\n'.join(f"('{c['id']}'::uuid, '{c['summary']}')" for c in chapters)
                + ") v(id, s) where d.id = v.id and d.summary is distinct from v.s;\n\n")]
    parts = _pack(doc_sql + sum_sql + link_sql + version_statements(versions))
    assert len(parts) <= 26, 'more than 26 parts; use another prefix'
    for old in PARTS.glob('43?_manual_v2.sql'):
        old.unlink()
    need = ','.join(f"'{uid('doc', f'MOO Ch.{n}')}'" for n in range(11))
    first = ("-- Stop with a plain message if the Introduction or a chapter is not in the Library yet.\n"
             "do $$ begin\n"
             f"  if (select count(*) from public.moo_documents where id = any(array[{need}]::uuid[])) < 11 then\n"
             "    raise exception 'The Introduction and Chapters 1 to 10 are not all loaded. Run seed parts 01 to 42 first.' using errcode = '23503';\n"
             "  end if;\nend $$;\n\n")
    later = ("-- Stop with a plain message if part 43a has not been run.\n"
             "do $$ begin\n"
             f"  if not exists (select 1 from public.moo_documents where id = '{uid('doc', 'MOO Annex O')}'::uuid) then\n"
             "    raise exception 'Run seed part 43a_manual_v2.sql first.' using errcode = '23503';\n"
             "  end if;\nend $$;\n\n")
    total = sum(len(v['body_md']) for v in versions)
    check = ("\n-- Check: every section of Draft 2.0 is loaded, complete.\n"
             f"select count(*) || ' of {len(versions)} sections, ' || case when sum(length(body_md)) = {total} then 'text complete'"
             f" else 'text differs: ' || sum(length(body_md)) || ' of {total} characters (normal only if a draft was corrected in the Library)' end\n"
             f"       as manual_draft_2 from public.moo_versions where id = any(array[{','.join(chr(39) + v['id'] + chr(39) for v in versions)}]::uuid[]);\n")
    for i, part in enumerate(parts):
        letter = chr(97 + i)
        body = (HEADER.replace('generate_seed.py from reference/*.xlsx', 'library_manual_v2.py from reference/moo/consolidated-v2.0')
                + f'-- Part 43{letter} ({i + 1} of {len(parts)}): {LABEL} of the Manual (28 Dec 2026), as drafts.\n'
                '-- Run after parts 01 to 42, in order. A part can be run again safely.\n'
                'begin;\n\n' + (first if i == 0 else later) + ''.join(t for _, t in part) + 'commit;\n'
                + (check if i == len(parts) - 1 else ''))
        (PARTS / f'43{letter}_manual_v2.sql').write_text(body, encoding='utf-8')
    return len(parts)


def replaced(ref):
    """Draft 1.0 sections whose content is now in the SOPs and Annexes A-O (Annex N traces each one)."""
    return [d for d in ref['moo_documents'] if d['status'] == 'draft'
            and (re.match(r'^(Annex \d+-[A-Z]|FORM HR-F\d\d)$', d['code']) or d['code'] == 'SOP 6-GIS-01')]


def write_retire(ref):
    rows = replaced(ref)
    ids = ',\n  '.join(f"'{d['id']}'  /* {d['code']} */" for d in rows)
    ids = ids.replace("'  /*", "'::uuid /*")
    RETIRE.write_text(f"""-- OPTIONAL. Set aside the {len(rows)} Draft 1.0 annexes, forms and SOP 6-GIS-01 that Consolidated Draft 2.0 replaces.
-- Run by hand after seed parts 43a onward, when the CDRRMO Head agrees. Not part of the automatic load.
-- The Library then lists them under superseded sections. Their text and versions stay readable.
-- Approved sections are not touched. To undo: run again with 'superseded' and 'draft' exchanged.
begin;
update public.moo_documents set status = 'superseded'
 where status in ('draft','in_review') and id in (
  {ids}
);
-- The Geo-COP checklist opens from SOP 4-10 instead of the section set aside.
update public.protocol_templates set document_id = '{uid('doc', 'SOP 4-10')}'
 where document_id = '{uid('doc', 'SOP 6-GIS-01')}';
commit;
""", encoding='utf-8')
    return len(rows)


def write_bundle(ref, new_docs, links, versions):
    """The offline copy keeps only the newest version of each document (4 MB precache limit, vite.config.ts)."""
    fresh = {d['id']: d for d in new_docs}
    ref['moo_documents'] = [fresh.pop(d['id'], d) for d in ref['moo_documents']] + list(fresh.values())
    have = {(l['document_id'], l['indicator_id']) for l in ref['moo_document_indicators']}
    ref['moo_document_indicators'] += [l for l in links if (l['document_id'], l['indicator_id']) not in have]
    mine = {v['document_id'] for v in versions}
    ref['moo_versions'] = ([v for v in ref['moo_versions'] if v['document_id'] not in mine]
                           + [dict(v, created_at=BUILT) for v in versions])
    REF.write_text(json.dumps(ref, ensure_ascii=False, indent=1), encoding='utf-8')


def main():
    ref = json.loads(REF.read_text(encoding='utf-8'))
    new_docs, links, versions = build(ref)
    retired = write_retire(ref)
    n = write_parts(new_docs, links, versions, [d for d in ref['moo_documents'] if d['id'] in {uid('doc', f'MOO Ch.{k}') for k in range(1, 11)}])
    write_bundle(ref, new_docs, links, versions)
    print(f'manual v2: {len(versions)} versions, {len(new_docs)} SOP and annex documents, {len(links)} indicator links, '
          f'{n} seed parts (43a-43{chr(96 + n)}), {retired} replaced sections listed')


if __name__ == '__main__':
    main()
