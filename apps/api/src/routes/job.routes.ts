import { Router, Request, Response, NextFunction } from 'express';
import { Prisma } from '@prisma/client';
import { prisma } from '../database/prisma';
import { authenticate, authorize, optionalAuthenticate } from '../middleware/auth';
import { validate } from '../middleware/validate';
import { createJobSchema, updateJobSchema } from '../validators/schemas';
import { sendPaginated, sendSuccess } from '../utils/response';
import { parsePagination, slugify } from '../utils/pagination';
import { BadRequestError, ForbiddenError, NotFoundError } from '../utils/errors';
import { calculateJobMatch } from '../services/aiMatching.service';

const router = Router();

async function syncJobSkills(jobId: string, skillNames: string[]) {
  await prisma.jobSkill.deleteMany({ where: { jobId } });
  const uniqueNames = [...new Set(skillNames.map((s) => s.trim()).filter(Boolean))];
  for (let i = 0; i < uniqueNames.length; i++) {
    const name = uniqueNames[i];
    const skill = await prisma.skill.upsert({
      where: { name },
      update: {},
      create: { name, category: 'TECHNICAL' },
    });
    await prisma.jobSkill.create({
      data: {
        jobId,
        skillId: skill.id,
        isRequired: i < 5,
        weight: i < 3 ? 2 : 1,
      },
    });
  }
}

// Public job listing with search, filtering, sorting, pagination
router.get('/', optionalAuthenticate, async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { page, limit, skip } = parsePagination(req.query as Record<string, unknown>, 10, 50);
    const search = typeof req.query.search === 'string' ? req.query.search.trim() : '';
    const location = typeof req.query.location === 'string' ? req.query.location.trim() : '';
    const employmentType = typeof req.query.employmentType === 'string' ? req.query.employmentType.trim() : '';
    const skill = typeof req.query.skill === 'string' ? req.query.skill.trim() : '';
    const salaryMin = req.query.salaryMin ? Number(req.query.salaryMin) : undefined;
    const experienceMax = req.query.experienceMax ? Number(req.query.experienceMax) : undefined;
    const sort = typeof req.query.sort === 'string' ? req.query.sort : 'newest';

    const where: Prisma.JobWhereInput = {
      status: 'PUBLISHED',
    };

    if (search) {
      where.OR = [
        { title: { contains: search } },
        { description: { contains: search } },
        { company: { name: { contains: search } } },
      ];
    }
    if (location) {
      where.location = { contains: location };
    }
    if (employmentType && employmentType !== 'ALL') {
      where.employmentType = employmentType;
    }
    if (salaryMin !== undefined && Number.isFinite(salaryMin)) {
      where.salaryMax = { gte: salaryMin };
    }
    if (experienceMax !== undefined && Number.isFinite(experienceMax)) {
      where.experienceMin = { lte: experienceMax };
    }
    if (skill) {
      where.jobSkills = {
        some: {
          skill: { name: { contains: skill } },
        },
      };
    }

    const orderBy: Prisma.JobOrderByWithRelationInput =
      sort === 'views' ? { viewsCount: 'desc' } : { createdAt: 'desc' };

    const [total, jobs] = await Promise.all([
      prisma.job.count({ where }),
      prisma.job.findMany({
        where,
        skip,
        take: limit,
        orderBy,
        include: {
          company: true,
          jobSkills: { include: { skill: true } },
          _count: { select: { applications: true } },
        },
      }),
    ]);

    // If authenticated candidate, attach match scores and saved status
    let savedJobIds = new Set<string>();
    let candidateInput: { resumeText: string; skills: string[]; experienceYears: number } | null = null;

    if (req.user?.role === 'CANDIDATE') {
      const [saved, primaryResume, profile] = await Promise.all([
        prisma.savedJob.findMany({ where: { userId: req.user.id }, select: { jobId: true } }),
        prisma.resume.findFirst({
          where: { userId: req.user.id },
          orderBy: [{ isPrimary: 'desc' }, { createdAt: 'desc' }],
          include: { resumeSkills: { include: { skill: true } } },
        }),
        prisma.candidateProfile.findUnique({ where: { userId: req.user.id } }),
      ]);
      savedJobIds = new Set(saved.map((s) => s.jobId));

      const skillNames = [
        ...(primaryResume?.resumeSkills.map((rs) => rs.skill.name) || []),
        ...(profile?.skillsText ? profile.skillsText.split(',').map((s) => s.trim()) : []),
      ].filter(Boolean);

      if (primaryResume || skillNames.length > 0) {
        candidateInput = {
          resumeText: primaryResume?.extractedText || profile?.skillsText || '',
          skills: skillNames,
          experienceYears: primaryResume?.experienceYears ?? profile?.yearsExperience ?? 0,
        };
      }
    }

    const enriched = await Promise.all(
      jobs.map(async (job) => {
        const match = candidateInput
          ? await calculateJobMatch(candidateInput, {
              title: job.title,
              description: job.description,
              requirements: job.requirements,
              experienceMin: job.experienceMin,
              experienceMax: job.experienceMax,
              skills: job.jobSkills.map((js) => ({
                name: js.skill.name,
                isRequired: js.isRequired,
                weight: js.weight,
              })),
            })
          : null;

        return {
          ...job,
          skills: job.jobSkills.map((js) => js.skill.name),
          isSaved: savedJobIds.has(job.id),
          matchScore: match?.overallScore ?? null,
        };
      })
    );

    if (sort === 'relevance' && candidateInput) {
      enriched.sort((a, b) => (b.matchScore ?? 0) - (a.matchScore ?? 0));
    }

    return sendPaginated(res, enriched, { page, limit, total });
  } catch (err) {
    next(err);
  }
});

// Recruiter's own jobs
router.get('/recruiter/mine', authenticate, authorize('RECRUITER'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const recruiter = await prisma.recruiterProfile.findUnique({
      where: { userId: req.user!.id },
    });
    if (!recruiter) {
      return sendSuccess(res, []);
    }
    const jobs = await prisma.job.findMany({
      where: { recruiterId: recruiter.id },
      orderBy: { createdAt: 'desc' },
      include: {
        company: true,
        jobSkills: { include: { skill: true } },
        _count: { select: { applications: true } },
      },
    });
    return sendSuccess(
      res,
      jobs.map((j) => ({ ...j, skills: j.jobSkills.map((js) => js.skill.name) }))
    );
  } catch (err) {
    next(err);
  }
});

// Saved jobs for candidate
router.get('/saved/list', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const saved = await prisma.savedJob.findMany({
      where: { userId: req.user!.id },
      orderBy: { createdAt: 'desc' },
      include: {
        job: {
          include: {
            company: true,
            jobSkills: { include: { skill: true } },
            _count: { select: { applications: true } },
          },
        },
      },
    });
    return sendSuccess(
      res,
      saved.map((s) => ({
        ...s.job,
        skills: s.job.jobSkills.map((js) => js.skill.name),
        savedAt: s.createdAt,
        isSaved: true,
      }))
    );
  } catch (err) {
    next(err);
  }
});

// Recommended jobs for candidate
router.get('/recommendations/me', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const [primaryResume, profile, jobs] = await Promise.all([
      prisma.resume.findFirst({
        where: { userId: req.user!.id },
        orderBy: [{ isPrimary: 'desc' }, { createdAt: 'desc' }],
        include: { resumeSkills: { include: { skill: true } } },
      }),
      prisma.candidateProfile.findUnique({ where: { userId: req.user!.id } }),
      prisma.job.findMany({
        where: { status: 'PUBLISHED' },
        include: {
          company: true,
          jobSkills: { include: { skill: true } },
          _count: { select: { applications: true } },
        },
      }),
    ]);

    const skillNames = [
      ...(primaryResume?.resumeSkills.map((rs) => rs.skill.name) || []),
      ...(profile?.skillsText ? profile.skillsText.split(',').map((s) => s.trim()) : []),
    ].filter(Boolean);

    const candidateInput = {
      resumeText: primaryResume?.extractedText || profile?.skillsText || profile?.bio || '',
      skills: skillNames,
      experienceYears: primaryResume?.experienceYears ?? profile?.yearsExperience ?? 0,
    };

    const scored = await Promise.all(
      jobs.map(async (job) => {
        const match = await calculateJobMatch(candidateInput, {
          title: job.title,
          description: job.description,
          requirements: job.requirements,
          experienceMin: job.experienceMin,
          experienceMax: job.experienceMax,
          skills: job.jobSkills.map((js) => ({
            name: js.skill.name,
            isRequired: js.isRequired,
            weight: js.weight,
          })),
        });
        return {
          ...job,
          skills: job.jobSkills.map((js) => js.skill.name),
          match,
          matchScore: match.overallScore,
        };
      })
    );

    scored.sort((a, b) => b.matchScore - a.matchScore);
    return sendSuccess(res, scored.slice(0, 6));
  } catch (err) {
    next(err);
  }
});

// Single job details
router.get('/:id', optionalAuthenticate, async (req: Request, res: Response, next: NextFunction) => {
  try {
    const job = await prisma.job.findUnique({
      where: { id: req.params.id },
      include: {
        company: true,
        recruiter: { include: { user: { select: { fullName: true, email: true } } } },
        jobSkills: { include: { skill: true } },
        _count: { select: { applications: true } },
      },
    });
    if (!job) throw NotFoundError('Job not found');

    // Track view
    await prisma.$transaction([
      prisma.job.update({ where: { id: job.id }, data: { viewsCount: { increment: 1 } } }),
      prisma.jobView.create({ data: { jobId: job.id, userId: req.user?.id } }),
    ]);

    let isSaved = false;
    let hasApplied = false;
    let match = null;

    if (req.user?.role === 'CANDIDATE') {
      const [saved, existingApp, primaryResume, profile] = await Promise.all([
        prisma.savedJob.findUnique({ where: { userId_jobId: { userId: req.user.id, jobId: job.id } } }),
        prisma.application.findUnique({ where: { jobId_candidateId: { jobId: job.id, candidateId: req.user.id } } }),
        prisma.resume.findFirst({
          where: { userId: req.user.id },
          orderBy: [{ isPrimary: 'desc' }, { createdAt: 'desc' }],
          include: { resumeSkills: { include: { skill: true } } },
        }),
        prisma.candidateProfile.findUnique({ where: { userId: req.user.id } }),
      ]);
      isSaved = Boolean(saved);
      hasApplied = Boolean(existingApp);

      const skillNames = [
        ...(primaryResume?.resumeSkills.map((rs) => rs.skill.name) || []),
        ...(profile?.skillsText ? profile.skillsText.split(',').map((s) => s.trim()) : []),
      ].filter(Boolean);

      if (primaryResume || skillNames.length > 0) {
        match = await calculateJobMatch(
          {
            resumeText: primaryResume?.extractedText || profile?.skillsText || '',
            skills: skillNames,
            experienceYears: primaryResume?.experienceYears ?? profile?.yearsExperience ?? 0,
          },
          {
            title: job.title,
            description: job.description,
            requirements: job.requirements,
            experienceMin: job.experienceMin,
            experienceMax: job.experienceMax,
            skills: job.jobSkills.map((js) => ({
              name: js.skill.name,
              isRequired: js.isRequired,
              weight: js.weight,
            })),
          }
        );
      }
    }

    return sendSuccess(res, {
      ...job,
      skills: job.jobSkills.map((js) => js.skill.name),
      isSaved,
      hasApplied,
      match,
    });
  } catch (err) {
    next(err);
  }
});

// Create job (Recruiter)
router.post(
  '/',
  authenticate,
  authorize('RECRUITER'),
  validate(createJobSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      let recruiter = await prisma.recruiterProfile.findUnique({
        where: { userId: req.user!.id },
      });
      if (!recruiter) {
        recruiter = await prisma.recruiterProfile.create({ data: { userId: req.user!.id } });
      }
      if (!recruiter.companyId) {
        const autoCompany = await prisma.company.create({
          data: {
            name: `${req.user!.fullName}'s Company`,
            slug: `${slugify(req.user!.fullName)}-co-${Date.now().toString(36)}`,
          },
        });
        recruiter = await prisma.recruiterProfile.update({
          where: { id: recruiter.id },
          data: { companyId: autoCompany.id },
        });
      }

      const { skills, applicationDeadline, ...fields } = req.body;
      if (fields.salaryMin && fields.salaryMax && fields.salaryMin > fields.salaryMax) {
        throw BadRequestError('Minimum salary cannot exceed maximum salary');
      }

      const job = await prisma.job.create({
        data: {
          ...fields,
          companyId: recruiter.companyId!,
          recruiterId: recruiter.id,
          applicationDeadline: applicationDeadline ? new Date(applicationDeadline) : null,
        },
      });

      if (skills && skills.length > 0) {
        await syncJobSkills(job.id, skills);
      }

      const full = await prisma.job.findUnique({
        where: { id: job.id },
        include: { company: true, jobSkills: { include: { skill: true } } },
      });

      return sendSuccess(
        res,
        { ...full, skills: full?.jobSkills.map((js) => js.skill.name) || [] },
        'Job posted successfully',
        201
      );
    } catch (err) {
      next(err);
    }
  }
);

// Update job (Owner Recruiter or Admin)
router.put(
  '/:id',
  authenticate,
  authorize('RECRUITER', 'ADMIN'),
  validate(updateJobSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const existing = await prisma.job.findUnique({
        where: { id: req.params.id },
        include: { recruiter: true },
      });
      if (!existing) throw NotFoundError('Job not found');

      if (req.user!.role === 'RECRUITER' && existing.recruiter.userId !== req.user!.id) {
        throw ForbiddenError('You can only edit your own job postings');
      }

      const { skills, applicationDeadline, ...fields } = req.body;
      await prisma.job.update({
        where: { id: existing.id },
        data: {
          ...fields,
          ...(applicationDeadline !== undefined
            ? { applicationDeadline: applicationDeadline ? new Date(applicationDeadline) : null }
            : {}),
        },
      });

      if (skills !== undefined) {
        await syncJobSkills(existing.id, skills);
      }

      const updated = await prisma.job.findUnique({
        where: { id: existing.id },
        include: { company: true, jobSkills: { include: { skill: true } } },
      });
      return sendSuccess(
        res,
        { ...updated, skills: updated?.jobSkills.map((js) => js.skill.name) || [] },
        'Job updated successfully'
      );
    } catch (err) {
      next(err);
    }
  }
);

// Delete job (Owner Recruiter or Admin)
router.delete(
  '/:id',
  authenticate,
  authorize('RECRUITER', 'ADMIN'),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const existing = await prisma.job.findUnique({
        where: { id: req.params.id },
        include: { recruiter: true },
      });
      if (!existing) throw NotFoundError('Job not found');

      if (req.user!.role === 'RECRUITER' && existing.recruiter.userId !== req.user!.id) {
        throw ForbiddenError('You can only delete your own job postings');
      }

      await prisma.job.delete({ where: { id: existing.id } });
      return sendSuccess(res, null, 'Job deleted successfully');
    } catch (err) {
      next(err);
    }
  }
);

// Save / unsave toggle
router.post(
  '/:id/save',
  authenticate,
  authorize('CANDIDATE'),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const job = await prisma.job.findUnique({ where: { id: req.params.id } });
      if (!job) throw NotFoundError('Job not found');

      const existing = await prisma.savedJob.findUnique({
        where: { userId_jobId: { userId: req.user!.id, jobId: job.id } },
      });

      if (existing) {
        await prisma.savedJob.delete({ where: { id: existing.id } });
        return sendSuccess(res, { saved: false }, 'Job removed from saved list');
      }

      await prisma.savedJob.create({
        data: { userId: req.user!.id, jobId: job.id },
      });
      return sendSuccess(res, { saved: true }, 'Job saved successfully', 201);
    } catch (err) {
      next(err);
    }
  }
);

export default router;
