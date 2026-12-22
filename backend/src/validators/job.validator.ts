import { z } from 'zod';

export const employmentTypeEnum = z.enum(['FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERNSHIP', 'REMOTE']);
export const jobStatusEnum = z.enum(['DRAFT', 'PUBLISHED', 'CLOSED', 'FLAGGED']);

export const createJobSchema = z.object({
  title: z.string().trim().min(3, 'Job title must be at least 3 characters').max(140),
  description: z.string().trim().min(20, 'Description must be at least 20 characters').max(10000),
  requirements: z.string().trim().max(5000).optional().nullable(),
  responsibilities: z.string().trim().max(5000).optional().nullable(),
  location: z.string().trim().min(2).max(120),
  salaryMin: z.coerce.number().int().min(0).max(5000000).optional().nullable(),
  salaryMax: z.coerce.number().int().min(0).max(5000000).optional().nullable(),
  currency: z.string().trim().length(3).default('USD'),
  experienceMin: z.coerce.number().int().min(0).max(40).default(0),
  experienceMax: z.coerce.number().int().min(0).max(40).optional().nullable(),
  employmentType: employmentTypeEnum.default('FULL_TIME'),
  status: z.enum(['DRAFT', 'PUBLISHED', 'CLOSED']).default('PUBLISHED'),
  applicationDeadline: z.string().optional().nullable(),
  skills: z.array(z.string().trim().min(1).max(60)).max(30).default([]),
});

export const updateJobSchema = createJobSchema.partial();

export const jobQuerySchema = z.object({
  search: z.string().trim().optional(),
  location: z.string().trim().optional(),
  employmentType: employmentTypeEnum.optional(),
  minSalary: z.coerce.number().int().min(0).optional(),
  maxSalary: z.coerce.number().int().min(0).optional(),
  minExperience: z.coerce.number().int().min(0).optional(),
  maxExperience: z.coerce.number().int().min(0).optional(),
  skills: z.string().trim().optional(), // comma-separated
  sortBy: z.enum(['newest', 'relevance', 'salary_desc']).default('newest'),
  page: z.coerce.number().int().min(1).default(1),
  limit: z.coerce.number().int().min(1).max(50).default(10),
});
