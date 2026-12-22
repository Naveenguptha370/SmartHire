import { describe, it, expect } from 'vitest';
import request from 'supertest';
import { app } from '../../src/app';

describe('Authentication validation & error edge cases', () => {
  it('rejects weak passwords during candidate registration', async () => {
    const res = await request(app).post('/api/auth/register/candidate').send({
      fullName: 'Weak Pass',
      email: 'weak@test.dev',
      password: 'short',
    });
    expect(res.status).toBe(400);
    expect(res.body.success).toBe(false);
  });

  it('rejects duplicate email registration with 409 Conflict', async () => {
    const email = `dup-${Date.now()}@test.dev`;
    const first = await request(app).post('/api/auth/register/candidate').send({
      fullName: 'First User',
      email,
      password: 'Password123',
    });
    expect(first.status).toBe(201);

    const second = await request(app).post('/api/auth/register/candidate').send({
      fullName: 'Second User',
      email,
      password: 'Password123',
    });
    expect(second.status).toBe(409);
  });

  it('rejects invalid credentials on login with 401', async () => {
    const res = await request(app).post('/api/auth/login').send({
      email: 'nobody@test.dev',
      password: 'WrongPassword1',
    });
    expect(res.status).toBe(401);
  });

  it('rejects malformed bearer token on /api/auth/me', async () => {
    const res = await request(app)
      .get('/api/auth/me')
      .set('Authorization', 'Bearer not-a-real-jwt');
    expect(res.status).toBe(401);
  });
});
