import { Router, Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { authenticate, authorize } from '../middleware/auth';
import { validate } from '../middleware/validate';
import { createInterviewSchema, updateInterviewSchema } from '../validators/schemas';
import { sendSuccess } from '../utils/response';
import { ForbiddenError, NotFoundError } from '../utils/errors';
import { createNotification } from '../services/notification.service';

const router = Router();

router.get('/', authenticate, async (req: Request, res: Response, next: NextFunction) => {
  try {
    let whereClause: Record<string, unknown> = {};
    if (req.user!.role === 'CANDIDATE') {
      whereClause = { application: { candidateId: req.user!.id } };
    } else if (req.user!.role === 'RECRUITER') {
      const recruiter = await prisma.recruiterProfile.findUnique({ where: { userId: req.user!.id } });
      if (!recruiter) return sendSuccess(res, []);
      whereClause = { application: { job: { recruiterId: recruiter.id } } };
    }

    const interviews = await prisma.interview.findMany({
      where: whereClause,
      orderBy: { scheduledAt: 'asc' },
      include: {
        application: {
          include: {
            job: { include: { company: true } },
            candidate: { select: { id: true, fullName: true, email: true } },
          },
        },
      },
    });
    return sendSuccess(res, interviews);
  } catch (err) {
    next(err);
  }
});

router.post(
  '/',
  authenticate,
  authorize('RECRUITER', 'ADMIN'),
  validate(createInterviewSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const app = await prisma.application.findUnique({
        where: { id: req.body.applicationId },
        include: { job: { include: { recruiter: true, company: true } } },
      });
      if (!app) throw NotFoundError('Application not found');

      if (req.user!.role === 'RECRUITER' && app.job.recruiter.userId !== req.user!.id) {
        throw ForbiddenError('You can only schedule interviews for your own job applicants');
      }

      const interview = await prisma.$transaction(async (tx) => {
        const created = await tx.interview.create({
          data: {
            applicationId: app.id,
            scheduledAt: new Date(req.body.scheduledAt),
            durationMinutes: req.body.durationMinutes,
            type: req.body.type,
            meetingLink: req.body.meetingLink ?? null,
            location: req.body.location ?? null,
            interviewerName: req.body.interviewerName ?? req.user!.fullName,
            status: 'SCHEDULED',
          },
        });
        await tx.application.update({
          where: { id: app.id },
          data: { status: 'INTERVIEW_SCHEDULED' },
        });
        return created;
      });

      await createNotification({
        userId: app.candidateId,
        type: 'INTERVIEW_SCHEDULED',
        title: 'Interview Scheduled',
        message: `An ${req.body.type.toLowerCase()} interview for ${app.job.title} at ${app.job.company.name} is scheduled on ${new Date(
          req.body.scheduledAt
        ).toLocaleString()}.`,
        link: '/candidate/applications',
      });

      return sendSuccess(res, interview, 'Interview scheduled successfully', 201);
    } catch (err) {
      next(err);
    }
  }
);

router.patch(
  '/:id',
  authenticate,
  authorize('RECRUITER', 'ADMIN'),
  validate(updateInterviewSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const existing = await prisma.interview.findUnique({
        where: { id: req.params.id },
        include: { application: { include: { job: { include: { recruiter: true } } } } },
      });
      if (!existing) throw NotFoundError('Interview not found');

      if (req.user!.role === 'RECRUITER' && existing.application.job.recruiter.userId !== req.user!.id) {
        throw ForbiddenError('Access denied');
      }

      const updated = await prisma.interview.update({
        where: { id: existing.id },
        data: {
          ...req.body,
          ...(req.body.scheduledAt ? { scheduledAt: new Date(req.body.scheduledAt) } : {}),
        },
      });

      await createNotification({
        userId: existing.application.candidateId,
        type: 'INTERVIEW_UPDATED',
        title: 'Interview Updated',
        message: `Your interview for ${existing.application.job.title} has been updated (${updated.status}).`,
        link: '/candidate/applications',
      });

      return sendSuccess(res, updated, 'Interview updated');
    } catch (err) {
      next(err);
    }
  }
);

export default router;
