import { z } from 'zod';

export const companySchema = z.object({
  name: z.string().trim().min(2).max(120),
  industry: z.string().trim().min(2).max(100),
  size: z.enum(['1-10', '11-50', '51-200', '201-500', '500+']).optional().nullable(),
  website: z.string().trim().url().or(z.literal('')).optional().nullable(),
  location: z.string().trim().min(2).max(120),
  description: z.string().trim().max(3000).optional().nullable(),
  logoUrl: z.string().trim().url().or(z.literal('')).optional().nullable(),
});

export const updateCompanySchema = companySchema.partial();
