// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { fromHtml, toHtml } from './richText';

const trip = (md: string) => { const d = document.createElement('div'); d.innerHTML = toHtml(md); return fromHtml(d); };

describe('editor rich text', () => {
  it('keeps bold, italic and links', () => {
    for (const md of ['Plain text', '**Bold** and *italic*', '[**<u>Annex</u>**](https://example.org/a)']) expect(trip(md)).toBe(md);
  });
  it('keeps typed symbols as text', () => {
    const d = document.createElement('div'); d.textContent = 'a * b [c]';
    expect(toHtml(fromHtml(d))).toBe('a * b [c]');
  });
});
