import { z } from 'zod';

export const applicationStatusEnum = z.enum([
  'APPLIED',
  'UNDER_REVIEW',
  'SHORTLISTED',
  'INTERVIEW_SCHEDULED',
  'REJECTED',
  'HIRED',
  'WITHDRAWN',
]);

export const createApplicationSchema = z.object({
  jobId: z.string().trim().min(1, 'Job ID is required'),
  resumeId: z.string().trim().optional().nullable(),
  coverLetter: z.string().trim().max(4000).optional().nullable(),
});

export const updateApplicationStatusSchema = z.object({
  status: z.enum(['UNDER_REVIEW', 'SHORTLISTED', 'INTERVIEW_SCHEDULED', 'REJECTED', 'HIRED']),
  recruiterNotes: z.string().trim().max(2000).optional().nullable(),
});
