import { describe, it, expect } from 'vitest';
import { hashPassword, verifyPassword } from '../../src/utils/password';

describe('Password hashing utility', () => {
  it('hashes a password and verifies it correctly', async () => {
    const plain = 'SmartHire@2026';
    const hash = await hashPassword(plain);
    expect(hash).not.toBe(plain);
    expect(await verifyPassword(plain, hash)).toBe(true);
    expect(await verifyPassword('WrongPass123', hash)).toBe(false);
  });
});
