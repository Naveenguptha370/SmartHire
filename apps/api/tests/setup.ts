import { execSync } from 'child_process';
import path from 'path';

process.env.NODE_ENV = 'test';
process.env.JWT_SECRET = 'test-secret-key-for-vitest-only';
process.env.DATABASE_URL = 'file:./test.db';

const apiRoot = path.resolve(__dirname, '..');

execSync('npx prisma db push --force-reset --skip-generate', {
  cwd: apiRoot,
  env: { ...process.env, DATABASE_URL: 'file:./test.db' },
  stdio: 'pipe',
});
