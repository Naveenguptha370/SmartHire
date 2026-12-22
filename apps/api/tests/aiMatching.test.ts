import { describe, it, expect } from 'vitest';
import {
  extractSkillsFromText,
  extractYearsExperience,
} from '../src/services/resumeParser.service';
import { calculateJobMatch } from '../src/services/aiMatching.service';

describe('Resume Parser & AI Matching Unit Tests', () => {
  it('extracts recognized skills from resume text', () => {
    const text = 'Built APIs with TypeScript, Node.js, Express.js, React, SQLite, Prisma, and Docker.';
    const skills = extractSkillsFromText(text).map((s) => s.name);

    expect(skills).toContain('TypeScript');
    expect(skills).toContain('Node.js');
    expect(skills).toContain('React');
    expect(skills).toContain('Prisma');
    expect(skills).toContain('Docker');
  });

  it('extracts years of experience from resume text', () => {
    expect(extractYearsExperience('Software engineer with 5+ years of experience in web dev')).toBe(5);
    expect(extractYearsExperience('Fresh graduate eager to learn')).toBe(0);
  });

  it('scores strong candidate match higher than weak candidate match', async () => {
    const job = {
      title: 'Full-Stack Engineer',
      description: 'Build TypeScript, React, and Node.js applications with PostgreSQL and Docker.',
      requirements: '3+ years experience with React, TypeScript, Node.js, SQL.',
      experienceMin: 3,
      skills: [
        { name: 'TypeScript', isRequired: true, weight: 2 },
        { name: 'React', isRequired: true, weight: 2 },
        { name: 'Node.js', isRequired: true, weight: 2 },
        { name: 'SQL', isRequired: true, weight: 1 },
        { name: 'Docker', isRequired: false, weight: 1 },
      ],
    };

    const strong = await calculateJobMatch(
      {
        resumeText: '4 years of experience with TypeScript, React, Node.js, SQL, Docker, and PostgreSQL.',
        skills: ['TypeScript', 'React', 'Node.js', 'SQL', 'Docker'],
        experienceYears: 4,
      },
      job
    );

    const weak = await calculateJobMatch(
      {
        resumeText: '1 year of experience in graphic design and Photoshop.',
        skills: ['Figma'],
        experienceYears: 1,
      },
      job
    );

    expect(strong.isFallback).toBe(true);
    expect(strong.provider).toBe('local-deterministic-v1');
    expect(strong.overallScore).toBeGreaterThan(weak.overallScore);
    expect(strong.matchingSkills).toContain('React');
    expect(weak.missingSkills.length).toBeGreaterThan(0);
  });
});
