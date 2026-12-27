import { marked } from 'marked';
import DOMPurify from 'dompurify';

/** Inline Markdown to safe HTML for the editor fields. */
export const toHtml = (md: string) => DOMPurify.sanitize(marked.parseInline(md, { async: false, gfm: true }) as string);

/** Editor HTML back to inline Markdown. Typed symbols are escaped so they stay as typed. */
export function fromNode(node: Node): string {
  if (node.nodeType === 3) return (node.textContent ?? '').replace(/[\\*`[\]<]/g, '\\$&').replace(/\u00a0/g, ' ');
  const el = node as HTMLElement;
  const inner = Array.from(el.childNodes).map(fromNode).join('');
  switch (el.tagName) {
    case 'STRONG': case 'B': return inner.trim() ? `**${inner}**` : inner;
    case 'EM': case 'I': return inner.trim() ? `*${inner}*` : inner;
    case 'U': return `<u>${inner}</u>`;
    case 'CODE': return `\`${el.textContent ?? ''}\``;
    case 'A': return `[${inner}](${el.getAttribute('href') ?? ''})`;
    case 'BR': return '<br>';
    case 'DIV': case 'P': return el.previousSibling ? `<br>${inner}` : inner;
    default: return inner;
  }
}
export const fromHtml = (el: HTMLElement) => Array.from(el.childNodes).map(fromNode).join('').replace(/(<br>)+$/, '');
