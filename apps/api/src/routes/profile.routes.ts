import { Router, Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { authenticate, authorize } from '../middleware/auth';
import { validate } from '../middleware/validate';
import { updateCandidateProfileSchema, updateRecruiterProfileSchema } from '../validators/schemas';
import { sendSuccess } from '../utils/response';
import { sanitizeUser } from '../utils/pagination';

const router = Router();

function computeProfileCompletion(user: {
  fullName?: string | null;
  phone?: string | null;
  candidateProfile?: {
    headline?: string | null;
    bio?: string | null;
    location?: string | null;
    currentTitle?: string | null;
    education?: string | null;
    skillsText?: string | null;
    yearsExperience?: number | null;
  } | null;
  resumeCount: number;
}): number {
  const checks = [
    Boolean(user.fullName),
    Boolean(user.phone),
    Boolean(user.candidateProfile?.headline),
    Boolean(user.candidateProfile?.bio),
    Boolean(user.candidateProfile?.location),
    Boolean(user.candidateProfile?.currentTitle),
    Boolean(user.candidateProfile?.education),
    Boolean(user.candidateProfile?.skillsText),
    user.resumeCount > 0,
  ];
  const done = checks.filter(Boolean).length;
  return Math.round((done / checks.length) * 100);
}

router.get(
  '/candidate',
  authenticate,
  authorize('CANDIDATE'),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const user = await prisma.user.findUnique({
        where: { id: req.user!.id },
        include: { candidateProfile: true },
      });
      const resumeCount = await prisma.resume.count({ where: { userId: req.user!.id } });
      const completion = computeProfileCompletion({
        fullName: user?.fullName,
        phone: user?.phone,
        candidateProfile: user?.candidateProfile,
        resumeCount,
      });

      return sendSuccess(res, {
        user: user ? sanitizeUser(user) : null,
        profileCompletion: completion,
      });
    } catch (err) {
      next(err);
    }
  }
);

router.put(
  '/candidate',
  authenticate,
  authorize('CANDIDATE'),
  validate(updateCandidateProfileSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { fullName, phone, ...profileFields } = req.body;

      const updated = await prisma.$transaction(async (tx) => {
        if (fullName !== undefined || phone !== undefined) {
          await tx.user.update({
            where: { id: req.user!.id },
            data: {
              ...(fullName !== undefined ? { fullName } : {}),
              ...(phone !== undefined ? { phone } : {}),
            },
          });
        }

        await tx.candidateProfile.upsert({
          where: { userId: req.user!.id },
          update: profileFields,
          create: { userId: req.user!.id, ...profileFields },
        });

        return tx.user.findUnique({
          where: { id: req.user!.id },
          include: { candidateProfile: true },
        });
      });

      const resumeCount = await prisma.resume.count({ where: { userId: req.user!.id } });
      const completion = computeProfileCompletion({
        fullName: updated?.fullName,
        phone: updated?.phone,
        candidateProfile: updated?.candidateProfile,
        resumeCount,
      });

      return sendSuccess(
        res,
        { user: updated ? sanitizeUser(updated) : null, profileCompletion: completion },
        'Candidate profile updated'
      );
    } catch (err) {
      next(err);
    }
  }
);

router.get(
  '/recruiter',
  authenticate,
  authorize('RECRUITER'),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const user = await prisma.user.findUnique({
        where: { id: req.user!.id },
        include: { recruiterProfile: { include: { company: true } } },
      });
      return sendSuccess(res, user ? sanitizeUser(user) : null);
    } catch (err) {
      next(err);
    }
  }
);

router.put(
  '/recruiter',
  authenticate,
  authorize('RECRUITER'),
  validate(updateRecruiterProfileSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { fullName, phone, ...profileFields } = req.body;
      const updated = await prisma.$transaction(async (tx) => {
        if (fullName !== undefined || phone !== undefined) {
          await tx.user.update({
            where: { id: req.user!.id },
            data: {
              ...(fullName !== undefined ? { fullName } : {}),
              ...(phone !== undefined ? { phone } : {}),
            },
          });
        }
        await tx.recruiterProfile.upsert({
          where: { userId: req.user!.id },
          update: profileFields,
          create: { userId: req.user!.id, ...profileFields },
        });
        return tx.user.findUnique({
          where: { id: req.user!.id },
          include: { recruiterProfile: { include: { company: true } } },
        });
      });
      return sendSuccess(res, updated ? sanitizeUser(updated) : null, 'Recruiter profile updated');
    } catch (err) {
      next(err);
    }
  }
);

export default router;
