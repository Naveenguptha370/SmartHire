import { describe, it, expect, beforeAll } from 'vitest';
import request from 'supertest';
import { app } from '../../src/app';

describe('Interview lifecycle & ownership authorization', () => {
  let candToken = '';
  let rec1Token = '';
  let rec2Token = '';
  let interviewId = '';

  beforeAll(async () => {
    const c = await request(app).post('/api/auth/register/candidate').send({
      fullName: 'IV Candidate',
      email: 'iv-cand@test.dev',
      password: 'Password123',
    });
    candToken = c.body.data.token;

    const r1 = await request(app).post('/api/auth/register/recruiter').send({
      fullName: 'IV Recruiter 1',
      email: 'iv-rec1@test.dev',
      password: 'Password123',
      companyName: 'IV Corp One',
    });
    rec1Token = r1.body.data.token;

    const r2 = await request(app).post('/api/auth/register/recruiter').send({
      fullName: 'IV Recruiter 2',
      email: 'iv-rec2@test.dev',
      password: 'Password123',
      companyName: 'IV Corp Two',
    });
    rec2Token = r2.body.data.token;

    const jobRes = await request(app)
      .post('/api/jobs')
      .set('Authorization', `Bearer ${rec1Token}`)
      .send({
        title: 'QA Engineer',
        description: 'Write automated unit and API integration tests with Vitest and Supertest.',
        location: 'Remote',
        employmentType: 'REMOTE',
        skills: ['Vitest', 'TypeScript'],
      });

    const appRes = await request(app)
      .post('/api/applications')
      .set('Authorization', `Bearer ${candToken}`)
      .send({ jobId: jobRes.body.data.job.id });

    const ivRes = await request(app)
      .post('/api/interviews')
      .set('Authorization', `Bearer ${rec1Token}`)
      .send({
        applicationId: appRes.body.data.application.id,
        scheduledAt: new Date(Date.now() + 72 * 3600 * 1000).toISOString(),
        type: 'ONLINE',
        meetingLink: 'https://meet.google.com/iv-test',
      });
    interviewId = ivRes.body.data.interview.id;
  });

  it('prevents another recruiter from updating an interview they do not own', async () => {
    const res = await request(app)
      .put(`/api/interviews/${interviewId}`)
      .set('Authorization', `Bearer ${rec2Token}`)
      .send({ status: 'CANCELLED' });
    expect(res.status).toBe(403);
  });

  it('allows owning recruiter to complete interview and record feedback', async () => {
    const res = await request(app)
      .put(`/api/interviews/${interviewId}`)
      .set('Authorization', `Bearer ${rec1Token}`)
      .send({ status: 'COMPLETED', feedback: 'Solid testing fundamentals.', rating: 5 });
    expect(res.status).toBe(200);
    expect(res.body.data.interview.status).toBe('COMPLETED');
    expect(res.body.data.interview.rating).toBe(5);
  });

  it('allows candidate to view their scheduled interview', async () => {
    const res = await request(app)
      .get('/api/interviews')
      .set('Authorization', `Bearer ${candToken}`);
    expect(res.status).toBe(200);
    expect(res.body.data.interviews.some((i: any) => i.id === interviewId)).toBe(true);
  });
});
