import { describe, it, expect } from 'vitest';
import { LocalDeterministicMatcher } from '../../src/services/matching/localMatcher';
import { extractSkillsFromText } from '../../src/utils/skillCatalog';

describe('Local AI Matching Engine', () => {
  const matcher = new LocalDeterministicMatcher();

  it('extracts skills from resume text accurately', () => {
    const skills = extractSkillsFromText(
      'Experienced in TypeScript, React, Node.js, PostgreSQL, Docker, and REST APIs.'
    );
    const names = skills.map((s) => s.name);
    expect(names).toContain('TypeScript');
    expect(names).toContain('React');
    expect(names).toContain('Node.js');
    expect(names).toContain('PostgreSQL');
    expect(names).toContain('Docker');
  });

  it('computes high score when candidate matches required skills and experience', async () => {
    const result = await matcher.computeMatch(
      {
        resumeText: 'Full-stack engineer experienced with React, TypeScript, Node.js, SQL, Docker, and REST APIs.',
        candidateSkills: ['React', 'TypeScript', 'Node.js', 'SQL', 'Docker'],
        experienceYears: 4,
        headline: 'Senior Full-Stack Developer',
      },
      {
        title: 'Full-Stack Engineer',
        description: 'Build scalable web apps using React, TypeScript, Node.js, SQL, and Docker.',
        requiredSkills: ['React', 'TypeScript', 'Node.js', 'SQL', 'Docker'],
        experienceMin: 3,
      }
    );

    expect(result.provider).toBe('local');
    expect(result.skillScore).toBe(100);
    expect(result.experienceScore).toBe(100);
    expect(result.overallScore).toBeGreaterThanOrEqual(80);
    expect(result.missingSkills).toHaveLength(0);
  });

  it('identifies missing skills and provides actionable suggestions', async () => {
    const result = await matcher.computeMatch(
      {
        resumeText: 'Frontend developer specializing in HTML, CSS, and React.',
        candidateSkills: ['HTML', 'CSS', 'React'],
        experienceYears: 1,
      },
      {
        title: 'Cloud Backend Engineer',
        description: 'Manage Kubernetes clusters, Go microservices, Terraform, and AWS.',
        requiredSkills: ['Go', 'Kubernetes', 'Terraform', 'AWS'],
        experienceMin: 4,
      }
    );

    expect(result.missingSkills).toEqual(expect.arrayContaining(['Go', 'Kubernetes', 'Terraform', 'AWS']));
    expect(result.overallScore).toBeLessThan(60);
    expect(result.suggestions.length).toBeGreaterThan(0);
  });
});
