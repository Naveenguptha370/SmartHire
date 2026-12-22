import { Prisma } from '@prisma/client';
import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';
import { buildPaginationMeta } from '../utils/apiResponse';
import { normalizeSkillName, extractSkillsFromText } from '../utils/skillCatalog';

async function syncJobSkills(jobId: string, skillNames: string[]) {
  await prisma.jobSkill.deleteMany({ where: { jobId } });

  const uniqueNormalized = new Map<string, { name: string; category: string }>();
  for (const raw of skillNames) {
    if (!raw.trim()) continue;
    const norm = normalizeSkillName(raw);
    uniqueNormalized.set(norm.name.toLowerCase(), norm);
  }

  for (const { name, category } of uniqueNormalized.values()) {
    const skill = await prisma.skill.upsert({
      where: { name },
      update: {},
      create: { name, category },
    });
    await prisma.jobSkill.create({
      data: { jobId, skillId: skill.id, isRequired: true },
    });
  }
}

export async function listPublicJobs(query: {
  search?: string;
  location?: string;
  employmentType?: string;
  minSalary?: number;
  maxSalary?: number;
  minExperience?: number;
  maxExperience?: number;
  skills?: string;
  sortBy?: 'newest' | 'relevance' | 'salary_desc';
  page: number;
  limit: number;
}) {
  const where: Prisma.JobWhereInput = { status: 'PUBLISHED' };
  const andConditions: Prisma.JobWhereInput[] = [];

  if (query.search) {
    andConditions.push({
      OR: [
        { title: { contains: query.search } },
        { description: { contains: query.search } },
        { company: { name: { contains: query.search } } },
        { skills: { some: { skill: { name: { contains: query.search } } } } },
      ],
    });
  }

  if (query.location) {
    andConditions.push({ location: { contains: query.location } });
  }

  if (query.employmentType) {
    andConditions.push({ employmentType: query.employmentType });
  }

  if (query.minSalary !== undefined) {
    andConditions.push({ salaryMax: { gte: query.minSalary } });
  }

  if (query.maxSalary !== undefined) {
    andConditions.push({ salaryMin: { lte: query.maxSalary } });
  }

  if (query.minExperience !== undefined) {
    andConditions.push({ experienceMin: { gte: query.minExperience } });
  }

  if (query.maxExperience !== undefined) {
    andConditions.push({ experienceMin: { lte: query.maxExperience } });
  }

  if (query.skills) {
    const requestedSkills = query.skills
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    if (requestedSkills.length > 0) {
      andConditions.push({
        skills: {
          some: {
            skill: {
              OR: requestedSkills.map((name) => ({ name: { contains: name } })),
            },
          },
        },
      });
    }
  }

  if (andConditions.length > 0) {
    where.AND = andConditions;
  }

  let orderBy: Prisma.JobOrderByWithRelationInput = { createdAt: 'desc' };
  if (query.sortBy === 'salary_desc') {
    orderBy = { salaryMax: 'desc' };
  } else if (query.sortBy === 'relevance') {
    orderBy = { viewsCount: 'desc' };
  }

  const skip = (query.page - 1) * query.limit;
  const [total, jobs] = await Promise.all([
    prisma.job.count({ where }),
    prisma.job.findMany({
      where,
      skip,
      take: query.limit,
      orderBy,
      include: {
        company: true,
        skills: { include: { skill: true } },
        _count: { select: { applications: true } },
      },
    }),
  ]);

  return {
    jobs,
    meta: buildPaginationMeta(query.page, query.limit, total),
  };
}

export async function getJobById(jobId: string, viewerUserId?: string) {
  const job = await prisma.job.findUnique({
    where: { id: jobId },
    include: {
      company: true,
      recruiter: {
        select: {
          id: true,
          title: true,
          user: { select: { fullName: true } },
        },
      },
      skills: { include: { skill: true } },
      _count: { select: { applications: true, savedJobs: true } },
    },
  });

  if (!job) {
    throw ApiError.notFound('Job not found');
  }

  // Record view asynchronously without blocking failure
  prisma.$transaction([
    prisma.job.update({ where: { id: jobId }, data: { viewsCount: { increment: 1 } } }),
    prisma.jobView.create({ data: { jobId, userId: viewerUserId || null } }),
  ]).catch(() => {});

  return job;
}

export async function listRecruiterJobs(recruiterProfileId: string) {
  return prisma.job.findMany({
    where: { recruiterId: recruiterProfileId },
    orderBy: { createdAt: 'desc' },
    include: {
      company: true,
      skills: { include: { skill: true } },
      _count: { select: { applications: true, views: true } },
    },
  });
}

export async function createJob(
  recruiterProfileId: string,
  companyId: string | null | undefined,
  data: {
    title: string;
    description: string;
    requirements?: string | null;
    responsibilities?: string | null;
    location: string;
    salaryMin?: number | null;
    salaryMax?: number | null;
    currency?: string;
    experienceMin?: number;
    experienceMax?: number | null;
    employmentType?: string;
    status?: string;
    applicationDeadline?: string | null;
    skills?: string[];
  }
) {
  if (!companyId) {
    throw ApiError.badRequest('Please configure your company profile before posting a job.');
  }

  if (data.salaryMin && data.salaryMax && data.salaryMin > data.salaryMax) {
    throw ApiError.badRequest('Minimum salary cannot exceed maximum salary');
  }

  const job = await prisma.job.create({
    data: {
      recruiterId: recruiterProfileId,
      companyId,
      title: data.title,
      description: data.description,
      requirements: data.requirements || null,
      responsibilities: data.responsibilities || null,
      location: data.location,
      salaryMin: data.salaryMin ?? null,
      salaryMax: data.salaryMax ?? null,
      currency: data.currency || 'USD',
      experienceMin: data.experienceMin ?? 0,
      experienceMax: data.experienceMax ?? null,
      employmentType: data.employmentType || 'FULL_TIME',
      status: data.status || 'PUBLISHED',
      applicationDeadline: data.applicationDeadline ? new Date(data.applicationDeadline) : null,
    },
  });

  // Use explicit skills if provided; otherwise extract from description & requirements
  const skillNames =
    data.skills && data.skills.length > 0
      ? data.skills
      : extractSkillsFromText(`${data.title} ${data.description} ${data.requirements || ''}`).map((s) => s.name);

  await syncJobSkills(job.id, skillNames);

  return prisma.job.findUnique({
    where: { id: job.id },
    include: { company: true, skills: { include: { skill: true } } },
  });
}

export async function updateJob(
  jobId: string,
  recruiterProfileId: string,
  role: string,
  data: {
    title?: string;
    description?: string;
    requirements?: string | null;
    responsibilities?: string | null;
    location?: string;
    salaryMin?: number | null;
    salaryMax?: number | null;
    currency?: string;
    experienceMin?: number;
    experienceMax?: number | null;
    employmentType?: string;
    status?: string;
    applicationDeadline?: string | null;
    skills?: string[];
  }
) {
  const existing = await prisma.job.findUnique({ where: { id: jobId } });
  if (!existing) throw ApiError.notFound('Job not found');
  if (role !== 'ADMIN' && existing.recruiterId !== recruiterProfileId) {
    throw ApiError.forbidden('You can only update your own job postings');
  }

  const { skills, applicationDeadline, ...rest } = data;
  await prisma.job.update({
    where: { id: jobId },
    data: {
      ...rest,
      ...(applicationDeadline !== undefined
        ? { applicationDeadline: applicationDeadline ? new Date(applicationDeadline) : null }
        : {}),
    },
  });

  if (skills) {
    await syncJobSkills(jobId, skills);
  }

  return prisma.job.findUnique({
    where: { id: jobId },
    include: { company: true, skills: { include: { skill: true } } },
  });
}

export async function deleteJob(jobId: string, recruiterProfileId: string, role: string) {
  const existing = await prisma.job.findUnique({ where: { id: jobId } });
  if (!existing) throw ApiError.notFound('Job not found');
  if (role !== 'ADMIN' && existing.recruiterId !== recruiterProfileId) {
    throw ApiError.forbidden('You can only delete your own job postings');
  }

  await prisma.job.delete({ where: { id: jobId } });
  return { message: 'Job deleted successfully' };
}

export async function listAvailableSkills() {
  return prisma.skill.findMany({
    orderBy: { name: 'asc' },
    select: {
      id: true,
      name: true,
      category: true,
      _count: { select: { jobSkills: true } },
    },
  });
}
