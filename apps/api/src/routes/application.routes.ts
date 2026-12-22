import { Router, Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { authenticate, authorize } from '../middleware/auth';
import { validate } from '../middleware/validate';
import { applyJobSchema, updateApplicationStatusSchema } from '../validators/schemas';
import { sendSuccess } from '../utils/response';
import { BadRequestError, ConflictError, ForbiddenError, NotFoundError } from '../utils/errors';
import { calculateJobMatch } from '../services/aiMatching.service';
import { createNotification } from '../services/notification.service';

const router = Router();

// Apply to a job (Candidate)
router.post(
  '/jobs/:jobId/apply',
  authenticate,
  authorize('CANDIDATE'),
  validate(applyJobSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const job = await prisma.job.findUnique({
        where: { id: req.params.jobId },
        include: {
          company: true,
          recruiter: true,
          jobSkills: { include: { skill: true } },
        },
      });
      if (!job || job.status !== 'PUBLISHED') {
        throw NotFoundError('This job is no longer accepting applications');
      }

      const duplicate = await prisma.application.findUnique({
        where: { jobId_candidateId: { jobId: job.id, candidateId: req.user!.id } },
      });
      if (duplicate) {
        throw ConflictError('You have already applied to this job');
      }

      const resumeId = req.body.resumeId || null;
      const resume = resumeId
        ? await prisma.resume.findFirst({
            where: { id: resumeId, userId: req.user!.id },
            include: { resumeSkills: { include: { skill: true } } },
          })
        : await prisma.resume.findFirst({
            where: { userId: req.user!.id },
            orderBy: [{ isPrimary: 'desc' }, { createdAt: 'desc' }],
            include: { resumeSkills: { include: { skill: true } } },
          });

      const profile = await prisma.candidateProfile.findUnique({ where: { userId: req.user!.id } });
      const skills = [
        ...(resume?.resumeSkills.map((rs) => rs.skill.name) || []),
        ...(profile?.skillsText ? profile.skillsText.split(',').map((s) => s.trim()) : []),
      ].filter(Boolean);

      const match = await calculateJobMatch(
        {
          resumeText: resume?.extractedText || profile?.skillsText || profile?.bio || '',
          skills,
          experienceYears: resume?.experienceYears ?? profile?.yearsExperience ?? 0,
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

      const application = await prisma.application.create({
        data: {
          jobId: job.id,
          candidateId: req.user!.id,
          resumeId: resume?.id ?? null,
          coverLetter: req.body.coverLetter ?? null,
          status: 'APPLIED',
          matchScore: match.overallScore,
          matchBreakdown: JSON.stringify(match),
        },
        include: {
          job: { include: { company: true } },
          resume: { select: { id: true, title: true, fileName: true } },
        },
      });

      await Promise.all([
        createNotification({
          userId: req.user!.id,
          type: 'APPLICATION_SUBMITTED',
          title: 'Application Submitted',
          message: `Your application for ${job.title} at ${job.company.name} has been submitted (${match.overallScore}% match).`,
          link: '/candidate/applications',
        }),
        createNotification({
          userId: job.recruiter.userId,
          type: 'APPLICATION_SUBMITTED',
          title: 'New Applicant Received',
          message: `${req.user!.fullName} applied for ${job.title} (${match.overallScore}% match).`,
          link: '/recruiter/applicants',
        }),
      ]);

      return sendSuccess(res, application, 'Application submitted successfully', 201);
    } catch (err) {
      next(err);
    }
  }
);

// Candidate's own applications
router.get('/me', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const applications = await prisma.application.findMany({
      where: { candidateId: req.user!.id },
      orderBy: { createdAt: 'desc' },
      include: {
        job: { include: { company: true, jobSkills: { include: { skill: true } } } },
        resume: { select: { id: true, title: true, fileName: true } },
        interviews: { orderBy: { scheduledAt: 'asc' } },
      },
    });
    return sendSuccess(res, applications);
  } catch (err) {
    next(err);
  }
});

// Withdraw application (Candidate)
router.patch('/:id/withdraw', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const app = await prisma.application.findUnique({ where: { id: req.params.id } });
    if (!app) throw NotFoundError('Application not found');
    if (app.candidateId !== req.user!.id) throw ForbiddenError('Access denied');
    if (['HIRED', 'WITHDRAWN', 'REJECTED'].includes(app.status)) {
      throw BadRequestError(`Cannot withdraw an application with status ${app.status}`);
    }

    const updated = await prisma.application.update({
      where: { id: app.id },
      data: { status: 'WITHDRAWN' },
    });
    return sendSuccess(res, updated, 'Application withdrawn');
  } catch (err) {
    next(err);
  }
});

// Recruiter's applicants across their jobs
router.get('/recruiter', authenticate, authorize('RECRUITER', 'ADMIN'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const jobId = typeof req.query.jobId === 'string' ? req.query.jobId : undefined;
    const status = typeof req.query.status === 'string' ? req.query.status : undefined;

    let whereClause: Record<string, unknown> = {};
    if (req.user!.role === 'RECRUITER') {
      const recruiter = await prisma.recruiterProfile.findUnique({ where: { userId: req.user!.id } });
      if (!recruiter) return sendSuccess(res, []);
      whereClause.job = { recruiterId: recruiter.id };
    }
    if (jobId) whereClause.jobId = jobId;
    if (status && status !== 'ALL') whereClause.status = status;

    const applications = await prisma.application.findMany({
      where: whereClause,
      orderBy: [{ matchScore: 'desc' }, { createdAt: 'desc' }],
      include: {
        job: { include: { company: true } },
        candidate: {
          select: {
            id: true,
            fullName: true,
            email: true,
            phone: true,
            candidateProfile: true,
          },
        },
        resume: {
          include: { resumeSkills: { include: { skill: true } } },
        },
        interviews: { orderBy: { scheduledAt: 'asc' } },
      },
    });
    return sendSuccess(res, applications);
  } catch (err) {
    next(err);
  }
});

// Update application status (Recruiter owner or Admin)
router.patch(
  '/:id/status',
  authenticate,
  authorize('RECRUITER', 'ADMIN'),
  validate(updateApplicationStatusSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const app = await prisma.application.findUnique({
        where: { id: req.params.id },
        include: { job: { include: { recruiter: true, company: true } } },
      });
      if (!app) throw NotFoundError('Application not found');

      if (req.user!.role === 'RECRUITER' && app.job.recruiter.userId !== req.user!.id) {
        throw ForbiddenError('You can only manage applicants for your own jobs');
      }

      const updated = await prisma.application.update({
        where: { id: app.id },
        data: {
          status: req.body.status,
          ...(req.body.recruiterNotes !== undefined ? { recruiterNotes: req.body.recruiterNotes } : {}),
        },
      });

      await createNotification({
        userId: app.candidateId,
        type: 'STATUS_CHANGED',
        title: 'Application Status Updated',
        message: `Your application for ${app.job.title} at ${app.job.company.name} is now ${req.body.status.replace(/_/g, ' ')}.`,
        link: '/candidate/applications',
      });

      return sendSuccess(res, updated, 'Application status updated');
    } catch (err) {
      next(err);
    }
  }
);

export default router;
