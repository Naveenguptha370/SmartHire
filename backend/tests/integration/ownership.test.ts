import { describe, it, expect, beforeAll } from 'vitest';
import request from 'supertest';
import { app } from '../../src/app';

describe('Resource ownership security checks', () => {
  let rec1Token = '';
  let rec2Token = '';
  let cand1Token = '';
  let cand2Token = '';
  let rec1JobId = '';
  let cand1AppId = '';

  beforeAll(async () => {
    const r1 = await request(app).post('/api/auth/register/recruiter').send({
      fullName: 'Owner Rec 1',
      email: 'own-r1@test.dev',
      password: 'Password123',
      companyName: 'OwnerCo One',
    });
    rec1Token = r1.body.data.token;

    const r2 = await request(app).post('/api/auth/register/recruiter').send({
      fullName: 'Owner Rec 2',
      email: 'own-r2@test.dev',
      password: 'Password123',
      companyName: 'OwnerCo Two',
    });
    rec2Token = r2.body.data.token;

    const c1 = await request(app).post('/api/auth/register/candidate').send({
      fullName: 'Owner Cand 1',
      email: 'own-c1@test.dev',
      password: 'Password123',
    });
    cand1Token = c1.body.data.token;

    const c2 = await request(app).post('/api/auth/register/candidate').send({
      fullName: 'Owner Cand 2',
      email: 'own-c2@test.dev',
      password: 'Password123',
    });
    cand2Token = c2.body.data.token;

    const job = await request(app)
      .post('/api/jobs')
      .set('Authorization', `Bearer ${rec1Token}`)
      .send({
        title: 'Security Engineer',
        description: 'Review API authorization, RBAC, and SQLite query safety.',
        location: 'Remote',
        employmentType: 'REMOTE',
        skills: ['Cybersecurity', 'Node.js'],
      });
    rec1JobId = job.body.data.job.id;

    const appRes = await request(app)
      .post('/api/applications')
      .set('Authorization', `Bearer ${cand1Token}`)
      .send({ jobId: rec1JobId });
    cand1AppId = appRes.body.data.application.id;
  });

  it('prevents another recruiter from editing or deleting someone else’s job', async () => {
    const putRes = await request(app)
      .put(`/api/jobs/${rec1JobId}`)
      .set('Authorization', `Bearer ${rec2Token}`)
      .send({ title: 'Hijacked Title' });
    expect(putRes.status).toBe(403);

    const delRes = await request(app)
      .delete(`/api/jobs/${rec1JobId}`)
      .set('Authorization', `Bearer ${rec2Token}`);
    expect(delRes.status).toBe(403);
  });

  it('prevents another recruiter from updating applicant status for a job they do not own', async () => {
    const res = await request(app)
      .patch(`/api/applications/${cand1AppId}/status`)
      .set('Authorization', `Bearer ${rec2Token}`)
      .send({ status: 'REJECTED' });
    expect(res.status).toBe(403);
  });

  it('prevents another candidate from withdrawing someone else’s application', async () => {
    const res = await request(app)
      .patch(`/api/applications/${cand1AppId}/withdraw`)
      .set('Authorization', `Bearer ${cand2Token}`);
    expect(res.status).toBe(404);
  });
});
