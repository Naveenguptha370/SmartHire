import { describe, it, expect, beforeAll } from 'vitest';
import request from 'supertest';
import { app } from '../../src/app';
import { prisma } from '../../src/database/prisma';
import { hashPassword } from '../../src/utils/password';

describe('SmartHire REST API Integration Tests', () => {
  let candidateToken = '';
  let recruiterToken = '';
  let adminToken = '';
  let jobId = '';
  let applicationId = '';

  beforeAll(async () => {
    await prisma.user.create({
      data: {
        email: 'admin-test@smarthire.dev',
        fullName: 'Test Admin',
        passwordHash: await hashPassword('Admin@1234'),
        role: 'ADMIN',
      },
    });
  });

  it('GET /api/health returns healthy status', async () => {
    const res = await request(app).get('/api/health');
    expect(res.status).toBe(200);
    expect(res.body.success).toBe(true);
    expect(res.body.status).toBe('healthy');
  });

  it('registers candidate and recruiter accounts without leaking passwordHash', async () => {
    const candRes = await request(app).post('/api/auth/register/candidate').send({
      fullName: 'Test Candidate',
      email: 'cand@test.dev',
      password: 'Password123',
      location: 'Remote',
    });
    expect(candRes.status).toBe(201);
    expect(candRes.body.data.token).toBeTruthy();
    expect(candRes.body.data.user.passwordHash).toBeUndefined();
    candidateToken = candRes.body.data.token;

    const recRes = await request(app).post('/api/auth/register/recruiter').send({
      fullName: 'Test Recruiter',
      email: 'rec@test.dev',
      password: 'Password123',
      companyName: 'TestCorp AI',
      industry: 'SaaS',
      companyLocation: 'San Francisco, CA',
    });
    expect(recRes.status).toBe(201);
    expect(recRes.body.data.user.passwordHash).toBeUndefined();
    recruiterToken = recRes.body.data.token;

    const adminLogin = await request(app).post('/api/auth/login').send({
      email: 'admin-test@smarthire.dev',
      password: 'Admin@1234',
    });
    expect(adminLogin.status).toBe(200);
    adminToken = adminLogin.body.data.token;
  });

  it('enforces RBAC on protected endpoints', async () => {
    const noAuth = await request(app).get('/api/admin/analytics');
    expect(noAuth.status).toBe(401);

    const candAdmin = await request(app)
      .get('/api/admin/analytics')
      .set('Authorization', `Bearer ${candidateToken}`);
    expect(candAdmin.status).toBe(403);

    const candPostJob = await request(app)
      .post('/api/jobs')
      .set('Authorization', `Bearer ${candidateToken}`)
      .send({ title: 'Unauthorized Job', description: 'Should fail validation/auth.', location: 'Remote' });
    expect(candPostJob.status).toBe(403);
  });

  it('allows recruiter to create, search, and retrieve a job', async () => {
    const createRes = await request(app)
      .post('/api/jobs')
      .set('Authorization', `Bearer ${recruiterToken}`)
      .send({
        title: 'Full-Stack TypeScript Engineer',
        description: 'Build reliable REST APIs and React dashboards with TypeScript, Node.js, and SQLite.',
        location: 'Remote',
        salaryMin: 110000,
        salaryMax: 145000,
        experienceMin: 2,
        employmentType: 'REMOTE',
        skills: ['TypeScript', 'React', 'Node.js', 'SQL'],
      });
    expect(createRes.status).toBe(201);
    jobId = createRes.body.data.job.id;

    const searchRes = await request(app).get('/api/jobs?search=TypeScript&employmentType=REMOTE');
    expect(searchRes.status).toBe(200);
    expect(searchRes.body.data.jobs.some((j: any) => j.id === jobId)).toBe(true);
  });

  it('supports candidate application, match scoring, and duplicate prevention', async () => {
    const matchRes = await request(app)
      .get(`/api/matching/job/${jobId}`)
      .set('Authorization', `Bearer ${candidateToken}`);
    expect(matchRes.status).toBe(200);
    expect(typeof matchRes.body.data.match.overallScore).toBe('number');

    const applyRes = await request(app)
      .post('/api/applications')
      .set('Authorization', `Bearer ${candidateToken}`)
      .send({ jobId, coverLetter: 'Excited to contribute to TestCorp AI.' });
    expect(applyRes.status).toBe(201);
    applicationId = applyRes.body.data.application.id;

    const dupRes = await request(app)
      .post('/api/applications')
      .set('Authorization', `Bearer ${candidateToken}`)
      .send({ jobId, coverLetter: 'Duplicate try' });
    expect(dupRes.status).toBe(409);
  });

  it('allows recruiter to schedule an interview and update status', async () => {
    const future = new Date(Date.now() + 48 * 3600 * 1000).toISOString();
    const ivRes = await request(app)
      .post('/api/interviews')
      .set('Authorization', `Bearer ${recruiterToken}`)
      .send({
        applicationId,
        scheduledAt: future,
        durationMins: 45,
        type: 'ONLINE',
        meetingLink: 'https://meet.google.com/test-room',
      });
    expect(ivRes.status).toBe(201);
    expect(ivRes.body.data.interview.status).toBe('SCHEDULED');

    const notifRes = await request(app)
      .get('/api/notifications')
      .set('Authorization', `Bearer ${candidateToken}`);
    expect(notifRes.status).toBe(200);
    expect(notifRes.body.data.notifications.length).toBeGreaterThan(0);
  });

  it('provides platform analytics to ADMIN', async () => {
    const res = await request(app)
      .get('/api/admin/analytics')
      .set('Authorization', `Bearer ${adminToken}`);
    expect(res.status).toBe(200);
    expect(res.body.data.stats.totalUsers).toBeGreaterThanOrEqual(3);
    expect(res.body.data.stats.totalJobs).toBeGreaterThanOrEqual(1);
    expect(res.body.data.stats.totalApplications).toBeGreaterThanOrEqual(1);
  });
});
