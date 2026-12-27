import { marked, type Tokens } from 'marked';
export type Block = { raw: string } & (
  | { kind: 'heading'; depth: number; text: string }
  | { kind: 'text'; text: string }
  | { kind: 'list'; mark: '-' | '1.'; start?: number; text: string }
  | { kind: 'table'; rows: string[][]; align: (string | null)[] }
  | { kind: 'other' });

export function toBlocks(md: string): Block[] {
  return marked.lexer(md).map((t): Block => {
    const raw = t.raw;
    if (t.type === 'heading') return { raw, kind: 'heading', depth: t.depth, text: t.text };
    if (t.type === 'paragraph' && !t.text.includes('![')) return { raw, kind: 'text', text: t.text };
    if (t.type === 'table') {
      const x = t as Tokens.Table;
      return { raw, kind: 'table', align: x.align, rows: [x.header, ...x.rows].map((r) => r.map((c) => c.text)) };
    }
    // Only flat lists are edited item by item; nested ones keep their source.
    if (t.type === 'list' && (t as Tokens.List).items.every((i) => !i.task && !i.text.includes('\n')))
      return { raw, kind: 'list', mark: t.ordered ? '1.' : '-', start: Number((t as Tokens.List).start) || 1, text: (t as Tokens.List).items.map((i) => i.text).join('\n') };
    return { raw, kind: 'other' };
  });
}

const cell = (s: string) => s.replace(/\n/g, ' ').replace(/\|/g, '\\|');
const rule = (a: string | null) => (a === 'center' ? ':---:' : a === 'right' ? '---:' : '---');

/** Rebuild one edited block, keeping the spacing that followed it. */
export function edited(b: Block): Block {
  const tail = /\n*$/.exec(b.raw)![0] || '\n';
  let s = b.raw.replace(/\n*$/, '');
  if (b.kind === 'heading') s = `${'#'.repeat(b.depth)} ${b.text.replace(/\n/g, ' ')}`;
  if (b.kind === 'text') s = b.text;
  if (b.kind === 'list') s = b.text.split('\n').map((l, i) => `${b.mark === '-' ? '-' : `${i + (b.start ?? 1)}.`} ${l}`).join('\n');
  if (b.kind === 'table') {
    const line = (r: string[]) => `| ${r.map(cell).join(' | ')} |`;
    s = [line(b.rows[0]!), `| ${b.align.map(rule).join(' | ')} |`, ...b.rows.slice(1).map(line)].join('\n');
  }
  return { ...b, raw: s + tail };
}
export const toMarkdown = (bs: Block[]) => bs.map((b) => b.raw).join('');
