export const logger = {
  info: (msg: string, meta?: unknown) => {
    if (process.env.NODE_ENV !== 'test') {
      console.log(`[INFO] ${new Date().toISOString()} - ${msg}`, meta ?? '');
    }
  },
  warn: (msg: string, meta?: unknown) => {
    if (process.env.NODE_ENV !== 'test') {
      console.warn(`[WARN] ${new Date().toISOString()} - ${msg}`, meta ?? '');
    }
  },
  error: (msg: string, meta?: unknown) => {
    if (process.env.NODE_ENV !== 'test') {
      console.error(`[ERROR] ${new Date().toISOString()} - ${msg}`, meta ?? '');
    }
  },
};
