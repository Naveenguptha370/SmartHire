import { Router, Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { authenticate, authorize } from '../middleware/auth';
import { validate } from '../middleware/validate';
import { companySchema } from '../validators/schemas';
import { sendSuccess } from '../utils/response';
import { slugify } from '../utils/pagination';
import { NotFoundError } from '../utils/errors';

const router = Router();

router.get('/', async (_req: Request, res: Response, next: NextFunction) => {
  try {
    const companies = await prisma.company.findMany({
      include: { _count: { select: { jobs: true } } },
      orderBy: { name: 'asc' },
    });
    return sendSuccess(res, companies);
  } catch (err) {
    next(err);
  }
});

router.get('/mine', authenticate, authorize('RECRUITER'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const profile = await prisma.recruiterProfile.findUnique({
      where: { userId: req.user!.id },
      include: { company: { include: { _count: { select: { jobs: true } } } } },
    });
    return sendSuccess(res, profile?.company ?? null);
  } catch (err) {
    next(err);
  }
});

router.post(
  '/mine',
  authenticate,
  authorize('RECRUITER'),
  validate(companySchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const profile = await prisma.recruiterProfile.upsert({
        where: { userId: req.user!.id },
        update: {},
        create: { userId: req.user!.id },
      });

      let company;
      if (profile.companyId) {
        company = await prisma.company.update({
          where: { id: profile.companyId },
          data: req.body,
        });
      } else {
        const slug = `${slugify(req.body.name) || 'company'}-${Date.now().toString(36)}`;
        company = await prisma.company.create({
          data: { ...req.body, slug },
        });
        await prisma.recruiterProfile.update({
          where: { id: profile.id },
          data: { companyId: company.id },
        });
      }

      return sendSuccess(res, company, 'Company profile saved');
    } catch (err) {
      next(err);
    }
  }
);

router.get('/:id', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const company = await prisma.company.findUnique({
      where: { id: req.params.id },
      include: {
        jobs: {
          where: { status: 'PUBLISHED' },
          orderBy: { createdAt: 'desc' },
        },
      },
    });
    if (!company) throw NotFoundError('Company not found');
    return sendSuccess(res, company);
  } catch (err) {
    next(err);
  }
});

export default router;
