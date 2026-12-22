import { Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { verifyAccessToken } from '../utils/jwt';
import { ForbiddenError, UnauthorizedError } from '../utils/errors';
import { UserRole } from '../types';

export async function authenticate(req: Request, _res: Response, next: NextFunction) {
  try {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      throw UnauthorizedError('Missing or invalid authorization header');
    }

    const token = authHeader.slice(7).trim();
    if (!token) {
      throw UnauthorizedError('Access token is required');
    }

    const payload = verifyAccessToken(token);
    const user = await prisma.user.findUnique({
      where: { id: payload.sub },
      select: {
        id: true,
        email: true,
        fullName: true,
        role: true,
        isActive: true,
        isSuspended: true,
      },
    });

    if (!user) {
      throw UnauthorizedError('User account no longer exists');
    }

    if (!user.isActive || user.isSuspended) {
      throw ForbiddenError('Your account has been deactivated or suspended');
    }

    req.user = {
      ...user,
      role: user.role as UserRole,
    };
    next();
  } catch (err) {
    if (err instanceof Error && (err.name === 'JsonWebTokenError' || err.name === 'TokenExpiredError')) {
      return next(UnauthorizedError('Invalid or expired access token'));
    }
    next(err);
  }
}

export async function optionalAuthenticate(req: Request, _res: Response, next: NextFunction) {
  try {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return next();
    }
    const token = authHeader.slice(7).trim();
    if (!token) return next();

    const payload = verifyAccessToken(token);
    const user = await prisma.user.findUnique({
      where: { id: payload.sub },
      select: {
        id: true,
        email: true,
        fullName: true,
        role: true,
        isActive: true,
        isSuspended: true,
      },
    });
    if (user && user.isActive && !user.isSuspended) {
      req.user = { ...user, role: user.role as UserRole };
    }
    next();
  } catch {
    next();
  }
}

export function authorize(...roles: UserRole[]) {
  return (req: Request, _res: Response, next: NextFunction) => {
    if (!req.user) {
      return next(UnauthorizedError());
    }
    if (!roles.includes(req.user.role)) {
      return next(ForbiddenError(`Requires role: ${roles.join(' or ')}`));
    }
    next();
  };
}
