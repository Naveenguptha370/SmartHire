import { describe, it, expect } from 'vitest';
import { sanitizeUser, slugify } from '../../src/utils/sanitize';
import { computeProfileCompletion } from '../../src/services/candidate.service';

describe('Core backend utilities', () => {
  it('strips passwordHash from user objects via sanitizeUser', () => {
    const raw = { id: '1', email: 'a@b.com', fullName: 'Alice', passwordHash: 'secret-hash' };
    const safe = sanitizeUser(raw);
    expect('passwordHash' in safe).toBe(false);
    expect(safe.email).toBe('a@b.com');
  });

  it('creates clean URL slugs with slugify', () => {
    expect(slugify('TechNova Labs, Inc.!')).toBe('technova-labs-inc');
    expect(slugify('  CloudScale   Systems  ')).toBe('cloudscale-systems');
  });

  it('calculates candidate profile completion percentage accurately', () => {
    const emptyScore = computeProfileCompletion({ resumesCount: 0 });
    expect(emptyScore).toBe(0);

    const fullScore = computeProfileCompletion({
      headline: 'Full-Stack Dev',
      bio: 'Experienced engineer',
      phone: '+1-555-0100',
      location: 'Remote',
      experienceYears: 3,
      education: 'B.S. CS',
      skillsSummary: 'TypeScript, React',
      githubUrl: 'https://github.com/demo',
      resumesCount: 1,
    });
    expect(fullScore).toBe(100);
  });
});
