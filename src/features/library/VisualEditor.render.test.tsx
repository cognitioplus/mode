import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { VisualEditor } from './VisualEditor';

const md = '# One\n\nIntro **bold**.\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\n## Two\n\n- first\n';

describe('visual editor', () => {
  it('shows one section without Markdown symbols and writes an added row', () => {
    const onChange = vi.fn();
    const { container } = render(<VisualEditor value={md} onChange={onChange} />);
    expect(container.textContent).not.toContain('**');
    expect(screen.queryByText('first')).toBeNull();
    fireEvent.click(screen.getByText('Add row'));
    expect(onChange.mock.lastCall![0]).toContain('| 1 | 2 |\n|  |  |\n');
    expect(onChange.mock.lastCall![0]).toContain('## Two\n\n- first\n');
  });
});
