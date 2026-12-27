import { useRef, useState } from 'react';
import { Button } from '@/components/ui';
import { edited, toBlocks, toMarkdown, type Block } from './blocks';
import { fromHtml, toHtml } from './richText';

/** A type-in-place field. It is filled once, so the cursor does not jump while typing. */
function Rich({ md, label, onChange, className = '' }: { md: string; label: string; onChange: (md: string) => void; className?: string }) {
  const [html] = useState(() => ({ __html: toHtml(md) }));
  return <div role="textbox" aria-label={label} aria-multiline contentEditable suppressContentEditableWarning
    className={`min-h-10 rounded-control border border-line p-2 ${className}`} dangerouslySetInnerHTML={html}
    onInput={(e) => onChange(fromHtml(e.currentTarget))}
    onPaste={(e) => { e.preventDefault(); document.execCommand('insertText', false, e.clipboardData.getData('text/plain')); }} />;
}

type Row = { id: number; b: Block; rev: number };
const NEW = {
  Paragraph: 'New paragraph\n\n',
  Heading: '## New heading\n\n',
  List: '- New item\n\n',
  Table: '| Column 1 | Column 2 |\n| --- | --- |\n|  |  |\n\n',
};

/** Edits a chapter in place: headings, text, lists and tables. No Markdown symbols. Works offline. */
export function VisualEditor({ value, onChange }: { value: string; onChange: (md: string) => void }) {
  const next = useRef(0);
  const make = (b: Block): Row => ({ id: next.current++, b, rev: 0 });
  const [rows, setRows] = useState<Row[]>(() => toBlocks(value).map(make));
  const [part, setPart] = useState<number | null>(null); // id of the heading being edited
  const commit = (r: Row[]) => { setRows(r); onChange(toMarkdown(r.map((x) => x.b))); };
  // reshape: rows or columns were added or removed, so the fields must be refilled
  const put = (id: number, b: Block, reshape = false) => commit(rows.map((r) => (r.id === id ? { ...r, b: edited(b), rev: r.rev + (reshape ? 1 : 0) } : r)));
  const remove = (id: number) => { if (window.confirm('Delete this whole block?')) commit(rows.filter((r) => r.id !== id)); };
  const add = (at: number, kind: keyof typeof NEW) => {
    const copy = [...rows];
    const prev = copy[at];
    if (prev && !prev.b.raw.endsWith('\n\n')) copy[at] = { ...prev, b: { ...prev.b, raw: prev.b.raw.replace(/\n*$/, '\n\n') } };
    copy.splice(at + 1, 0, make(toBlocks(NEW[kind])[0]!));
    commit(copy);
  };

  const body = ({ id, b }: Row) => {
    if (b.kind === 'table') {
      const set = (t: string[][], align = b.align, reshape = true) => put(id, { ...b, rows: t, align }, reshape);
      return (
        <div className="space-y-2">
          <div className="overflow-x-auto"><table className="min-w-full border-collapse"><tbody>
            {b.rows.map((r, y) => (
              <tr key={y}>
                {r.map((c, x) => (
                  <td key={x} className="min-w-40 align-top">
                    <Rich md={c} label={`Row ${y + 1}, column ${x + 1}`} className={y === 0 ? 'font-bold' : ''}
                      onChange={(v) => set(b.rows.map((q, n) => (n === y ? q.map((o, m) => (m === x ? v : o)) : q)), b.align, false)} />
                  </td>
                ))}
                <td>{y > 0 && <Button variant="secondary" tip="Delete this row" onClick={() => set(b.rows.filter((_, n) => n !== y))}>Delete row</Button>}</td>
              </tr>
            ))}
          </tbody></table></div>
          <div className="flex flex-wrap gap-2">
            <Button variant="secondary" tip="Add an empty row at the bottom" onClick={() => set([...b.rows, b.rows[0]!.map(() => '')])}>Add row</Button>
            <Button variant="secondary" tip="Add an empty column on the right" onClick={() => set(b.rows.map((r) => [...r, '']), [...b.align, null])}>Add column</Button>
            {b.rows[0]!.length > 1 && <Button variant="secondary" tip="Delete the last column" onClick={() => { if (window.confirm('Delete the last column?')) set(b.rows.map((r) => r.slice(0, -1)), b.align.slice(0, -1)); }}>Delete column</Button>}
          </div>
        </div>
      );
    }
    if (b.kind === 'list') {
      const items = b.text.split('\n');
      const set = (l: string[], reshape = false) => put(id, { ...b, text: l.join('\n') }, reshape);
      return (
        <div className="space-y-2">
          {items.map((t, i) => (
            <div key={i} className="flex items-start gap-2">
              <span className="pt-2">{b.mark === '-' ? '•' : `${i + (b.start ?? 1)}.`}</span>
              <div className="flex-1"><Rich md={t} label={`List item ${i + 1}`} onChange={(v) => set(items.map((o, n) => (n === i ? v : o)))} /></div>
              {items.length > 1 && <Button variant="secondary" tip="Delete this item" onClick={() => set(items.filter((_, n) => n !== i), true)}>Delete</Button>}
            </div>
          ))}
          <Button variant="secondary" tip="Add an item at the end" onClick={() => set([...items, ''], true)}>Add item</Button>
        </div>
      );
    }
    if (b.kind === 'heading' || b.kind === 'text') return <Rich md={b.text} label={b.kind === 'heading' ? 'Heading' : 'Paragraph'}
      className={b.kind === 'heading' ? 'text-lg font-bold' : ''} onChange={(v) => put(id, { ...b, text: v })} />;
    return <p className="text-sm text-muted">A figure or special block is kept here unchanged.</p>;
  };

  // One section at a time keeps a long chapter fast on a phone.
  const heads = rows.flatMap((r, i) => (r.b.kind === 'heading' ? [{ i, id: r.id, depth: r.b.depth, text: r.b.text.replace(/[*_<>]|\/?u>/g, '') }] : []));
  const at = Math.max(0, heads.findIndex((h) => h.id === part));
  const from = at === 0 ? 0 : heads[at]!.i;
  const to = heads[at + 1]?.i ?? rows.length;

  return (
    <div className="space-y-4">
      {heads.length > 1 && <label className="block text-sm text-muted">Section to edit
        <select className="mt-1 block w-full rounded-control border border-line bg-transparent p-2 text-ink" value={heads[at]!.id} onChange={(e) => setPart(Number(e.target.value))}>
          {heads.map((h) => <option key={h.id} value={h.id}>{`${'— '.repeat(Math.max(0, h.depth - 1))}${h.text}`}</option>)}
        </select>
      </label>}
      {rows.map((row, i) => (i < from || i >= to || (row.b.kind === 'other' && !row.b.raw.trim())) ? null : (
        <div key={`${row.id}.${row.rev}`} className="space-y-1">
          {body(row)}
          <div className="flex flex-wrap items-center gap-2 text-sm text-muted">
            <select aria-label="Add below" value="" className="rounded-control border border-line bg-transparent p-1"
              onChange={(e) => add(i, e.target.value as keyof typeof NEW)}>
              <option value="">Add below…</option>
              {Object.keys(NEW).map((k) => <option key={k}>{k}</option>)}
            </select>
            {row.b.kind !== 'other' && <button type="button" className="underline" onClick={() => remove(row.id)}>Delete block</button>}
          </div>
        </div>
      ))}
    </div>
  );
}
