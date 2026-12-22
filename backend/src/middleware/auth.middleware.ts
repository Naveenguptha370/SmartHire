import { Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { verifyAccessToken } from '../utils/jwt';
import { ApiError } from '../utils/apiError';
import { UserRole } from '../types/auth.types';

export async function authenticate(req: Request, _res: Response, next: NextFunction): Promise<void> {
  try {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      throw ApiError.unauthorized('Missing or invalid Authorization header');
    }

    const token = authHeader.slice(7).trim();
    if (!token) {
      throw ApiError.unauthorized('Authentication token is required');
    }

    const payload = verifyAccessToken(token);
    const user = await prisma.user.findUnique({
      where: { id: payload.userId },
      include: {
        candidateProfile: { select: { id: true } },
        recruiterProfile: { select: { id: true, companyId: true } },
      },
    });

    if (!user || !user.isActive) {
      throw ApiError.unauthorized('Account not found or inactive');
    }

    if (user.isSuspended) {
      throw ApiError.forbidden('Your account has been suspended. Please contact support.');
    }

    req.user = {
      id: user.id,
      email: user.email,
      fullName: user.fullName,
      role: user.role as UserRole,
      isActive: user.isActive,
      isSuspended: user.isSuspended,
      candidateProfileId: user.candidateProfile?.id ?? null,
      recruiterProfileId: user.recruiterProfile?.id ?? null,
      companyId: user.recruiterProfile?.companyId ?? null,
    };

    next();
  } catch (err) {
    if (err instanceof ApiError) {
      return next(err);
    }
    return next(ApiError.unauthorized('Invalid or expired authentication token'));
  }
}

export async function optionalAuthenticate(req: Request, _res: Response, next: NextFunction): Promise<void> {
  try {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return next();
    }
    const token = authHeader.slice(7).trim();
    if (!token) return next();

    const payload = verifyAccessToken(token);
    const user = await prisma.user.findUnique({
      where: { id: payload.userId },
      include: {
        candidateProfile: { select: { id: true } },
        recruiterProfile: { select: { id: true, companyId: true } },
      },
    });

    if (user && user.isActive && !user.isSuspended) {
      req.user = {
        id: user.id,
        email: user.email,
        fullName: user.fullName,
        role: user.role as UserRole,
        isActive: user.isActive,
        isSuspended: user.isSuspended,
        candidateProfileId: user.candidateProfile?.id ?? null,
        recruiterProfileId: user.recruiterProfile?.id ?? null,
        companyId: user.recruiterProfile?.companyId ?? null,
      };
    }
  } catch {
    // Ignore invalid optional token
  }
  next();
}

export function authorize(...allowedRoles: UserRole[]) {
  return (req: Request, _res: Response, next: NextFunction): void => {
    if (!req.user) {
      return next(ApiError.unauthorized('Authentication required'));
    }
    if (!allowedRoles.includes(req.user.role)) {
      return next(ApiError.forbidden(`Requires one of the following roles: ${allowedRoles.join(', ')}`));
    }
    next();
  };
}
