import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { edited, toBlocks, toMarkdown } from './blocks';

describe('visual editor blocks', () => {
  it('leaves an untouched chapter byte-for-byte the same', () => {
    const md = readFileSync('reference/moo/MOO_Ch1_v1.3.md', 'utf8').replace(/\r\n/g, '\n');
    expect(toMarkdown(toBlocks(md))).toBe(md);
  });
  it('writes an added table row and escapes pipes', () => {
    const t = toBlocks('| A | B |\n|---|---|\n| 1 | 2 |\n')[0]!;
    if (t.kind !== 'table') throw new Error('no table');
    expect(edited({ ...t, rows: [...t.rows, ['x|y', '']] }).raw).toBe('| A | B |\n| --- | --- |\n| 1 | 2 |\n| x\\|y |  |\n');
  });
});
