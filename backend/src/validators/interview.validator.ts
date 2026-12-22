import { z } from 'zod';

export const createInterviewSchema = z.object({
  applicationId: z.string().trim().min(1, 'Application ID is required'),
  scheduledAt: z.string().min(1, 'Interview date and time are required'),
  durationMins: z.coerce.number().int().min(15).max(240).default(45),
  type: z.enum(['ONLINE', 'OFFLINE']).default('ONLINE'),
  meetingLink: z.string().trim().url('Meeting link must be a valid URL').or(z.literal('')).optional().nullable(),
  location: z.string().trim().max(200).optional().nullable(),
  interviewer: z.string().trim().max(150).optional().nullable(),
});

export const updateInterviewSchema = z.object({
  scheduledAt: z.string().optional(),
  durationMins: z.coerce.number().int().min(15).max(240).optional(),
  type: z.enum(['ONLINE', 'OFFLINE']).optional(),
  meetingLink: z.string().trim().url('Meeting link must be a valid URL').or(z.literal('')).optional().nullable(),
  location: z.string().trim().max(200).optional().nullable(),
  status: z.enum(['SCHEDULED', 'COMPLETED', 'CANCELLED', 'RESCHEDULED']).optional(),
  interviewer: z.string().trim().max(150).optional().nullable(),
  feedback: z.string().trim().max(3000).optional().nullable(),
  rating: z.coerce.number().int().min(1).max(5).optional().nullable(),
});
