import { execSync } from 'child_process';
import fs from 'fs';
import path from 'path';

process.env.NODE_ENV = 'test';
process.env.DATABASE_URL = 'file:./test.db';
process.env.JWT_SECRET = 'test-jwt-secret-key-minimum-32-characters-long';

const testDbPath = path.resolve(process.cwd(), 'prisma', 'test.db');

beforeAll(() => {
  if (fs.existsSync(testDbPath)) {
    fs.unlinkSync(testDbPath);
  }
  execSync('npx prisma db push --skip-generate --force-reset', {
    stdio: 'ignore',
    env: { ...process.env, DATABASE_URL: 'file:./test.db' },
  });
});
