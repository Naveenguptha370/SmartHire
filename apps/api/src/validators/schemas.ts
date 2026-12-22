import { z } from 'zod';

export const registerSchema = z.object({
  body: z.object({
    fullName: z.string().trim().min(2, 'Full name must be at least 2 characters').max(100),
    email: z.string().trim().email('Please provide a valid email address'),
    password: z
      .string()
      .min(8, 'Password must be at least 8 characters')
      .max(128),
    role: z.enum(['CANDIDATE', 'RECRUITER']).default('CANDIDATE'),
    companyName: z.string().trim().min(2).max(120).optional(),
    phone: z.string().trim().max(30).optional(),
  }),
});

export const loginSchema = z.object({
  body: z.object({
    email: z.string().trim().email('Please provide a valid email address'),
    password: z.string().min(1, 'Password is required'),
  }),
});

export const updateCandidateProfileSchema = z.object({
  body: z.object({
    fullName: z.string().trim().min(2).max(100).optional(),
    phone: z.string().trim().max(30).optional().nullable(),
    headline: z.string().trim().max(160).optional().nullable(),
    bio: z.string().trim().max(2000).optional().nullable(),
    location: z.string().trim().max(120).optional().nullable(),
    yearsExperience: z.coerce.number().int().min(0).max(50).optional(),
    currentTitle: z.string().trim().max(120).optional().nullable(),
    expectedSalary: z.coerce.number().int().min(0).max(10000000).optional().nullable(),
    linkedinUrl: z.string().trim().max(300).optional().nullable(),
    githubUrl: z.string().trim().max(300).optional().nullable(),
    portfolioUrl: z.string().trim().max(300).optional().nullable(),
    education: z.string().trim().max(300).optional().nullable(),
    skillsText: z.string().trim().max(1000).optional().nullable(),
    openToWork: z.boolean().optional(),
  }),
});

export const updateRecruiterProfileSchema = z.object({
  body: z.object({
    fullName: z.string().trim().min(2).max(100).optional(),
    phone: z.string().trim().max(30).optional().nullable(),
    designation: z.string().trim().max(120).optional().nullable(),
    department: z.string().trim().max(120).optional().nullable(),
    bio: z.string().trim().max(1500).optional().nullable(),
    linkedinUrl: z.string().trim().max(300).optional().nullable(),
  }),
});

export const companySchema = z.object({
  body: z.object({
    name: z.string().trim().min(2).max(120),
    description: z.string().trim().max(2000).optional().nullable(),
    industry: z.string().trim().max(100).optional().nullable(),
    size: z.string().trim().max(50).optional().nullable(),
    location: z.string().trim().max(120).optional().nullable(),
    website: z.string().trim().max(300).optional().nullable(),
    logoUrl: z.string().trim().max(300).optional().nullable(),
    foundedYear: z.coerce.number().int().min(1800).max(2030).optional().nullable(),
  }),
});

export const createJobSchema = z.object({
  body: z.object({
    title: z.string().trim().min(3).max(160),
    description: z.string().trim().min(20).max(8000),
    responsibilities: z.string().trim().max(4000).optional().nullable(),
    requirements: z.string().trim().max(4000).optional().nullable(),
    location: z.string().trim().min(2).max(120),
    salaryMin: z.coerce.number().int().min(0).max(10000000).optional().nullable(),
    salaryMax: z.coerce.number().int().min(0).max(10000000).optional().nullable(),
    currency: z.string().trim().min(3).max(5).default('USD'),
    experienceMin: z.coerce.number().int().min(0).max(40).default(0),
    experienceMax: z.coerce.number().int().min(0).max(40).optional().nullable(),
    employmentType: z.enum(['FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERNSHIP', 'REMOTE']).default('FULL_TIME'),
    status: z.enum(['DRAFT', 'PUBLISHED', 'CLOSED', 'ARCHIVED']).default('PUBLISHED'),
    isRemote: z.boolean().default(false),
    applicationDeadline: z.string().optional().nullable(),
    skills: z.array(z.string().trim().min(1).max(60)).default([]),
  }),
});

export const updateJobSchema = z.object({
  body: createJobSchema.shape.body.partial(),
});

export const applyJobSchema = z.object({
  body: z.object({
    resumeId: z.string().trim().optional().nullable(),
    coverLetter: z.string().trim().max(4000).optional().nullable(),
  }),
});

export const updateApplicationStatusSchema = z.object({
  body: z.object({
    status: z.enum([
      'APPLIED',
      'UNDER_REVIEW',
      'SHORTLISTED',
      'INTERVIEW_SCHEDULED',
      'REJECTED',
      'HIRED',
      'WITHDRAWN',
    ]),
    recruiterNotes: z.string().trim().max(2000).optional().nullable(),
  }),
});

export const createInterviewSchema = z.object({
  body: z.object({
    applicationId: z.string().trim().min(1),
    scheduledAt: z.string().trim().min(1),
    durationMinutes: z.coerce.number().int().min(15).max(240).default(45),
    type: z.enum(['ONLINE', 'IN_PERSON', 'PHONE']).default('ONLINE'),
    meetingLink: z.string().trim().max(500).optional().nullable(),
    location: z.string().trim().max(300).optional().nullable(),
    interviewerName: z.string().trim().max(120).optional().nullable(),
  }),
});

export const updateInterviewSchema = z.object({
  body: z.object({
    scheduledAt: z.string().trim().optional(),
    durationMinutes: z.coerce.number().int().min(15).max(240).optional(),
    type: z.enum(['ONLINE', 'IN_PERSON', 'PHONE']).optional(),
    meetingLink: z.string().trim().max(500).optional().nullable(),
    location: z.string().trim().max(300).optional().nullable(),
    status: z.enum(['SCHEDULED', 'COMPLETED', 'CANCELLED', 'RESCHEDULED']).optional(),
    feedback: z.string().trim().max(3000).optional().nullable(),
    interviewerName: z.string().trim().max(120).optional().nullable(),
  }),
});
