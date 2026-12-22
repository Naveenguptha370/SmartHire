import { createApp } from './app';
import { env } from './config/env';
import { logger } from './config/logger';

const app = createApp();

app.listen(env.port, () => {
  logger.info(`SmartHire API running on http://localhost:${env.port} (${env.nodeEnv})`);
  logger.info(`AI Provider: ${env.aiProvider} (deterministic local fallback active)`);
});
