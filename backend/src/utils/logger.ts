const timestamp = () => new Date().toISOString();

export const logger = {
  info: (message: string, meta?: unknown) => {
    if (process.env.NODE_ENV !== 'test') {
      console.log(`[${timestamp()}] INFO: ${message}`, meta ?? '');
    }
  },
  warn: (message: string, meta?: unknown) => {
    if (process.env.NODE_ENV !== 'test') {
      console.warn(`[${timestamp()}] WARN: ${message}`, meta ?? '');
    }
  },
  error: (message: string, meta?: unknown) => {
    console.error(`[${timestamp()}] ERROR: ${message}`, meta ?? '');
  },
};
