import { z } from 'zod';

export const updateUserStatusSchema = z.object({
  isActive: z.boolean().optional(),
  isSuspended: z.boolean().optional(),
  role: z.enum(['CANDIDATE', 'RECRUITER', 'ADMIN']).optional(),
});

export const moderateJobSchema = z.object({
  status: z.enum(['DRAFT', 'PUBLISHED', 'CLOSED', 'FLAGGED']),
  reason: z.string().trim().max(500).optional(),
});
