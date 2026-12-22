import { describe, it, expect } from 'vitest';
import { prisma } from '../../src/database/prisma';

describe('SQLite Prisma database constraints', () => {
  it('enforces unique email constraint on User', async () => {
    const email = `unique-${Date.now()}@test.dev`;
    await prisma.user.create({
      data: { email, fullName: 'First User', passwordHash: 'hash1', role: 'CANDIDATE' },
    });

    await expect(
      prisma.user.create({
        data: { email, fullName: 'Second User', passwordHash: 'hash2', role: 'CANDIDATE' },
      })
    ).rejects.toThrow();
  });

  it('cascades deletion from User to CandidateProfile and Notifications', async () => {
    const user = await prisma.user.create({
      data: {
        email: `cascade-${Date.now()}@test.dev`,
        fullName: 'Cascade User',
        passwordHash: 'hash',
        role: 'CANDIDATE',
        candidateProfile: { create: { headline: 'Temp' } },
        notifications: {
          create: { type: 'SYSTEM', title: 'Hi', message: 'Welcome' },
        },
      },
      include: { candidateProfile: true },
    });

    await prisma.user.delete({ where: { id: user.id } });

    const profile = await prisma.candidateProfile.findUnique({ where: { userId: user.id } });
    const notifs = await prisma.notification.findMany({ where: { userId: user.id } });
    expect(profile).toBeNull();
    expect(notifs).toHaveLength(0);
  });
});
