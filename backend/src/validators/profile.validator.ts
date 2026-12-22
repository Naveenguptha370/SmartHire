import { z } from 'zod';

const optionalUrl = z
  .string()
  .trim()
  .url('Must be a valid URL')
  .or(z.literal(''))
  .optional()
  .nullable();

export const updateCandidateProfileSchema = z.object({
  fullName: z.string().trim().min(2).max(100).optional(),
  headline: z.string().trim().max(160).optional().nullable(),
  bio: z.string().trim().max(2000).optional().nullable(),
  phone: z.string().trim().max(30).optional().nullable(),
  location: z.string().trim().max(120).optional().nullable(),
  experienceYears: z.coerce.number().int().min(0).max(50).optional(),
  education: z.string().trim().max(300).optional().nullable(),
  linkedinUrl: optionalUrl,
  githubUrl: optionalUrl,
  portfolioUrl: optionalUrl,
  expectedSalary: z.coerce.number().int().min(0).max(2000000).optional().nullable(),
  availability: z.enum(['IMMEDIATE', 'TWO_WEEKS', 'ONE_MONTH', 'NOT_LOOKING']).optional().nullable(),
  preferredType: z.enum(['FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERNSHIP', 'REMOTE']).optional().nullable(),
  skillsSummary: z.string().trim().max(1000).optional().nullable(),
});

export const updateRecruiterProfileSchema = z.object({
  fullName: z.string().trim().min(2).max(100).optional(),
  title: z.string().trim().max(120).optional().nullable(),
  phone: z.string().trim().max(30).optional().nullable(),
  bio: z.string().trim().max(2000).optional().nullable(),
  linkedinUrl: optionalUrl,
});
