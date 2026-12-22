import { describe, it, expect, afterAll } from 'vitest';
import request from 'supertest';
import { createApp } from '../src/app';
import { prisma } from '../src/database/prisma';

const app = createApp();

describe('SmartHire API Integration Tests', () => {
  let candidateToken = '';
  let recruiterToken = '';
  let createdJobId = '';
  let applicationId = '';

  afterAll(async () => {
    await prisma.$disconnect();
  });

  it('GET /api/health returns healthy status', async () => {
    const res = await request(app).get('/api/health');
    expect(res.status).toBe(200);
    expect(res.body.success).toBe(true);
  });

  it('registers a candidate and prevents duplicate email registration', async () => {
    const res = await request(app).post('/api/auth/register').send({
      fullName: 'Test Candidate',
      email: 'cand.test@smarthire.dev',
      password: 'Password123!',
      role: 'CANDIDATE',
    });

    expect(res.status).toBe(201);
    expect(res.body.data.token).toBeTruthy();
    expect(res.body.data.user.passwordHash).toBeUndefined();
    candidateToken = res.body.data.token;

    const dup = await request(app).post('/api/auth/register').send({
      fullName: 'Test Candidate Dup',
      email: 'cand.test@smarthire.dev',
      password: 'Password123!',
      role: 'CANDIDATE',
    });
    expect(dup.status).toBe(409);
  });

  it('registers a recruiter and posts a job', async () => {
    const reg = await request(app).post('/api/auth/register').send({
      fullName: 'Test Recruiter',
      email: 'rec.test@smarthire.dev',
      password: 'Password123!',
      role: 'RECRUITER',
      companyName: 'TestCorp Labs',
    });
    expect(reg.status).toBe(201);
    recruiterToken = reg.body.data.token;

    const jobRes = await request(app)
      .post('/api/jobs')
      .set('Authorization', `Bearer ${recruiterToken}`)
      .send({
        title: 'TypeScript Full-Stack Developer',
        description: 'We are looking for a skilled TypeScript, React, and Node.js engineer to join our product team.',
        requirements: '2+ years with React, TypeScript, Node.js, and SQL.',
        location: 'Remote',
        salaryMin: 90000,
        salaryMax: 120000,
        experienceMin: 2,
        employmentType: 'REMOTE',
        status: 'PUBLISHED',
        isRemote: true,
        skills: ['TypeScript', 'React', 'Node.js', 'SQL'],
      });

    expect(jobRes.status).toBe(201);
    expect(jobRes.body.data.title).toBe('TypeScript Full-Stack Developer');
    createdJobId = jobRes.body.data.id;
  });

  it('enforces RBAC: candidate cannot create jobs or access admin analytics', async () => {
    const jobAttempt = await request(app)
      .post('/api/jobs')
      .set('Authorization', `Bearer ${candidateToken}`)
      .send({
        title: 'Unauthorized Job',
        description: 'Should be rejected because the caller is a candidate role.',
        location: 'Remote',
      });
    expect(jobAttempt.status).toBe(403);

    const adminAttempt = await request(app)
      .get('/api/analytics/admin')
      .set('Authorization', `Bearer ${candidateToken}`);
    expect(adminAttempt.status).toBe(403);
  });

  it('allows candidate to search jobs, apply once, prevents duplicates, and recruiter schedules interview', async () => {
    const list = await request(app).get('/api/jobs?search=TypeScript');
    expect(list.status).toBe(200);
    expect(list.body.data.length).toBeGreaterThanOrEqual(1);

    const apply = await request(app)
      .post(`/api/applications/jobs/${createdJobId}/apply`)
      .set('Authorization', `Bearer ${candidateToken}`)
      .send({ coverLetter: 'Excited to join TestCorp Labs!' });
    expect(apply.status).toBe(201);
    expect(typeof apply.body.data.matchScore).toBe('number');
    applicationId = apply.body.data.id;

    const dupApply = await request(app)
      .post(`/api/applications/jobs/${createdJobId}/apply`)
      .set('Authorization', `Bearer ${candidateToken}`)
      .send({ coverLetter: 'Duplicate attempt' });
    expect(dupApply.status).toBe(409);

    const shortlist = await request(app)
      .patch(`/api/applications/${applicationId}/status`)
      .set('Authorization', `Bearer ${recruiterToken}`)
      .send({ status: 'SHORTLISTED' });
    expect(shortlist.status).toBe(200);
    expect(shortlist.body.data.status).toBe('SHORTLISTED');

    const interview = await request(app)
      .post('/api/interviews')
      .set('Authorization', `Bearer ${recruiterToken}`)
      .send({
        applicationId,
        scheduledAt: new Date(Date.now() + 86400000).toISOString(),
        durationMinutes: 45,
        type: 'ONLINE',
        meetingLink: 'https://meet.example.com/interview-1',
      });
    expect(interview.status).toBe(201);

    const notifs = await request(app)
      .get('/api/notifications')
      .set('Authorization', `Bearer ${candidateToken}`);
    expect(notifs.status).toBe(200);
    expect(notifs.body.data.notifications.length).toBeGreaterThanOrEqual(2);
  });
});
