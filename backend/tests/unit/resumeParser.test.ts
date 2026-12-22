import { describe, it, expect } from 'vitest';
import { cleanExtractedText } from '../../src/services/resumeParser.service';
import { normalizeSkillName } from '../../src/utils/skillCatalog';

describe('Resume parser and skill normalization utilities', () => {
  it('cleans excessive whitespace and control characters from extracted text', () => {
    const raw = 'React   Developer\r\n\r\n\r\nSkills:\tTypeScript,   Node.js\u0000!';
    const cleaned = cleanExtractedText(raw);
    expect(cleaned).toBe('React Developer\n\nSkills: TypeScript, Node.js !');
  });

  it('normalizes known skill aliases to canonical names', () => {
    expect(normalizeSkillName('reactjs')).toEqual({ name: 'React', category: 'TECHNICAL' });
    expect(normalizeSkillName('k8s')).toEqual({ name: 'Kubernetes', category: 'TOOL' });
    expect(normalizeSkillName('postgres')).toEqual({ name: 'PostgreSQL', category: 'TECHNICAL' });
  });
});
