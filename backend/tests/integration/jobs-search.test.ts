import { describe, it, expect, beforeAll } from 'vitest';
import request from 'supertest';
import { app } from '../../src/app';

describe('Job search, filtering, and pagination', () => {
  let recToken = '';

  beforeAll(async () => {
    const r = await request(app).post('/api/auth/register/recruiter').send({
      fullName: 'Search Recruiter',
      email: 'search-rec@test.dev',
      password: 'Password123',
      companyName: 'SearchCo Labs',
    });
    recToken = r.body.data.token;

    const jobs = [
      {
        title: 'Junior React Developer',
        description: 'Frontend UI work with React, TypeScript, and Tailwind CSS.',
        location: 'Austin, TX',
        salaryMin: 70000,
        salaryMax: 90000,
        experienceMin: 0,
        employmentType: 'FULL_TIME',
        skills: ['React', 'TypeScript'],
      },
      {
        title: 'Senior Kubernetes Architect',
        description: 'Cloud infrastructure leadership with Kubernetes, Terraform, and AWS.',
        location: 'Remote',
        salaryMin: 160000,
        salaryMax: 200000,
        experienceMin: 6,
        employmentType: 'REMOTE',
        skills: ['Kubernetes', 'AWS', 'Terraform'],
      },
      {
        title: 'Backend Python Engineer',
        description: 'API engineering with Python, FastAPI, Docker, and PostgreSQL.',
        location: 'Remote',
        salaryMin: 120000,
        salaryMax: 150000,
        experienceMin: 3,
        employmentType: 'REMOTE',
        skills: ['Python', 'FastAPI', 'Docker'],
      },
    ];

    for (const j of jobs) {
      await request(app).post('/api/jobs').set('Authorization', `Bearer ${recToken}`).send(j);
    }
  });

  it('filters jobs by minimum salary and employment type', async () => {
    const res = await request(app).get('/api/jobs?employmentType=REMOTE&minSalary=155000');
    expect(res.status).toBe(200);
    expect(res.body.data.jobs).toHaveLength(1);
    expect(res.body.data.jobs[0].title).toBe('Senior Kubernetes Architect');
  });

  it('filters jobs by skill keyword', async () => {
    const res = await request(app).get('/api/jobs?skills=FastAPI');
    expect(res.status).toBe(200);
    expect(res.body.data.jobs).toHaveLength(1);
    expect(res.body.data.jobs[0].title).toBe('Backend Python Engineer');
  });

  it('paginates results accurately and returns metadata', async () => {
    const res = await request(app).get('/api/jobs?limit=2&page=1');
    expect(res.status).toBe(200);
    expect(res.body.data.jobs).toHaveLength(2);
    expect(res.body.meta.total).toBeGreaterThanOrEqual(3);
    expect(res.body.meta.totalPages).toBeGreaterThanOrEqual(2);
  });
});
