import { Router, Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { comparePassword, hashPassword } from '../utils/password';
import { signAccessToken } from '../utils/jwt';
import { sanitizeUser, slugify } from '../utils/pagination';
import { sendSuccess } from '../utils/response';
import { ConflictError, ForbiddenError, UnauthorizedError } from '../utils/errors';
import { authenticate } from '../middleware/auth';
import { validate } from '../middleware/validate';
import { authRateLimiter } from '../middleware/rateLimiter';
import { loginSchema, registerSchema } from '../validators/schemas';
import { logAudit } from '../services/audit.service';
import { UserRole } from '../types';

const router = Router();

router.post(
  '/register',
  authRateLimiter,
  validate(registerSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { fullName, email, password, role, companyName, phone } = req.body;
      const normalizedEmail = email.toLowerCase();

      const existing = await prisma.user.findUnique({ where: { email: normalizedEmail } });
      if (existing) {
        throw ConflictError('An account with this email already exists');
      }

      const passwordHash = await hashPassword(password);

      const user = await prisma.$transaction(async (tx) => {
        const created = await tx.user.create({
          data: {
            fullName,
            email: normalizedEmail,
            passwordHash,
            role,
            phone,
          },
        });

        if (role === 'CANDIDATE') {
          await tx.candidateProfile.create({
            data: { userId: created.id },
          });
        } else if (role === 'RECRUITER') {
          let companyId: string | null = null;
          if (companyName) {
            const baseSlug = slugify(companyName) || 'company';
            const slug = `${baseSlug}-${Date.now().toString(36)}`;
            const company = await tx.company.create({
              data: {
                name: companyName,
                slug,
              },
            });
            companyId = company.id;
          }
          await tx.recruiterProfile.create({
            data: {
              userId: created.id,
              companyId,
            },
          });
        }

        return created;
      });

      const token = signAccessToken({
        sub: user.id,
        email: user.email,
        role: user.role as UserRole,
      });

      await logAudit({
        userId: user.id,
        action: 'USER_REGISTER',
        entityType: 'USER',
        entityId: user.id,
        details: `Registered as ${role}`,
        ipAddress: req.ip,
      });

      return sendSuccess(
        res,
        { token, user: sanitizeUser(user) },
        'Account created successfully',
        201
      );
    } catch (err) {
      next(err);
    }
  }
);

router.post(
  '/login',
  authRateLimiter,
  validate(loginSchema),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { email, password } = req.body;
      const normalizedEmail = email.toLowerCase();

      const user = await prisma.user.findUnique({
        where: { email: normalizedEmail },
        include: {
          candidateProfile: true,
          recruiterProfile: { include: { company: true } },
        },
      });

      if (!user) {
        throw UnauthorizedError('Invalid email or password');
      }

      const valid = await comparePassword(password, user.passwordHash);
      if (!valid) {
        throw UnauthorizedError('Invalid email or password');
      }

      if (!user.isActive || user.isSuspended) {
        throw ForbiddenError('Your account has been deactivated or suspended');
      }

      await prisma.user.update({
        where: { id: user.id },
        data: { lastLoginAt: new Date() },
      });

      const token = signAccessToken({
        sub: user.id,
        email: user.email,
        role: user.role as UserRole,
      });

      await logAudit({
        userId: user.id,
        action: 'USER_LOGIN',
        entityType: 'USER',
        entityId: user.id,
        ipAddress: req.ip,
      });

      return sendSuccess(res, { token, user: sanitizeUser(user) }, 'Login successful');
    } catch (err) {
      next(err);
    }
  }
);

router.get('/me', authenticate, async (req: Request, res: Response, next: NextFunction) => {
  try {
    const user = await prisma.user.findUnique({
      where: { id: req.user!.id },
      include: {
        candidateProfile: true,
        recruiterProfile: { include: { company: true } },
      },
    });
    if (!user) {
      throw UnauthorizedError('User not found');
    }
    return sendSuccess(res, sanitizeUser(user));
  } catch (err) {
    next(err);
  }
});

router.post('/logout', authenticate, async (req: Request, res: Response) => {
  await logAudit({
    userId: req.user?.id,
    action: 'USER_LOGOUT',
    entityType: 'USER',
    entityId: req.user?.id,
    ipAddress: req.ip,
  });
  return sendSuccess(res, null, 'Logged out successfully');
});

export default router;
