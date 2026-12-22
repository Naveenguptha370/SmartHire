import { app } from './app';
import { env } from './config/env';
import { logger } from './utils/logger';
import { disconnectDatabase } from './database/prisma';

const server = app.listen(env.port, () => {
  logger.info(`SmartHire API running on http://localhost:${env.port} (${env.nodeEnv})`);
  logger.info(`AI Matching provider: ${env.aiProvider}`);
});

const shutdown = async (signal: string) => {
  logger.info(`${signal} received. Shutting down gracefully...`);
  server.close(async () => {
    await disconnectDatabase();
    process.exit(0);
  });
};

process.on('SIGTERM', () => shutdown('SIGTERM'));
process.on('SIGINT', () => shutdown('SIGINT'));
