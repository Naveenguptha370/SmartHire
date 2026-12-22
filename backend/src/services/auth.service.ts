import { prisma } from '../database/prisma';
import { hashPassword, verifyPassword } from '../utils/password';
import { signAccessToken } from '../utils/jwt';
import { ApiError } from '../utils/apiError';
import { sanitizeUser, slugify } from '../utils/sanitize';
import { UserRole } from '../types/auth.types';

export async function registerCandidate(input: {
  fullName: string;
  email: string;
  password: string;
  location?: string;
  headline?: string;
}) {
  const existing = await prisma.user.findUnique({ where: { email: input.email } });
  if (existing) {
    throw ApiError.conflict('An account with this email already exists');
  }

  const passwordHash = await hashPassword(input.password);
  const user = await prisma.user.create({
    data: {
      fullName: input.fullName,
      email: input.email,
      passwordHash,
      role: 'CANDIDATE',
      candidateProfile: {
        create: {
          location: input.location || null,
          headline: input.headline || null,
        },
      },
    },
    include: { candidateProfile: true },
  });

  await prisma.notification.create({
    data: {
      userId: user.id,
      type: 'SYSTEM',
      title: 'Welcome to SmartHire!',
      message: 'Complete your profile and upload your resume to unlock personalized job match scores.',
      link: '/candidate/profile',
    },
  });

  const token = signAccessToken({
    userId: user.id,
    email: user.email,
    role: user.role as UserRole,
    fullName: user.fullName,
  });

  return { token, user: sanitizeUser(user) };
}

export async function registerRecruiter(input: {
  fullName: string;
  email: string;
  password: string;
  companyName: string;
  industry?: string;
  companyLocation?: string;
  title?: string;
}) {
  const existing = await prisma.user.findUnique({ where: { email: input.email } });
  if (existing) {
    throw ApiError.conflict('An account with this email already exists');
  }

  const baseSlug = slugify(input.companyName) || 'company';
  let slug = baseSlug;
  const existingSlug = await prisma.company.findUnique({ where: { slug } });
  if (existingSlug) {
    slug = `${baseSlug}-${Date.now().toString(36)}`;
  }

  const passwordHash = await hashPassword(input.password);
  const user = await prisma.$transaction(async (tx) => {
    const company = await tx.company.create({
      data: {
        name: input.companyName,
        slug,
        industry: input.industry || 'Technology',
        location: input.companyLocation || 'Remote',
      },
    });

    return tx.user.create({
      data: {
        fullName: input.fullName,
        email: input.email,
        passwordHash,
        role: 'RECRUITER',
        recruiterProfile: {
          create: {
            companyId: company.id,
            title: input.title || 'Recruiter',
          },
        },
      },
      include: { recruiterProfile: { include: { company: true } } },
    });
  });

  const token = signAccessToken({
    userId: user.id,
    email: user.email,
    role: user.role as UserRole,
    fullName: user.fullName,
  });

  return { token, user: sanitizeUser(user) };
}

export async function loginUser(input: { email: string; password: string }) {
  const user = await prisma.user.findUnique({
    where: { email: input.email },
    include: {
      candidateProfile: true,
      recruiterProfile: { include: { company: true } },
    },
  });

  if (!user) {
    throw ApiError.unauthorized('Invalid email or password');
  }

  if (!user.isActive) {
    throw ApiError.unauthorized('This account is inactive');
  }

  if (user.isSuspended) {
    throw ApiError.forbidden('This account has been suspended');
  }

  const valid = await verifyPassword(input.password, user.passwordHash);
  if (!valid) {
    throw ApiError.unauthorized('Invalid email or password');
  }

  const token = signAccessToken({
    userId: user.id,
    email: user.email,
    role: user.role as UserRole,
    fullName: user.fullName,
  });

  return { token, user: sanitizeUser(user) };
}

export async function getCurrentUser(userId: string) {
  const user = await prisma.user.findUnique({
    where: { id: userId },
    include: {
      candidateProfile: {
        include: {
          resumes: { orderBy: { uploadedAt: 'desc' }, select: { id: true, originalName: true, isPrimary: true, uploadedAt: true, fileSize: true } },
        },
      },
      recruiterProfile: { include: { company: true } },
    },
  });

  if (!user) {
    throw ApiError.notFound('User not found');
  }

  return sanitizeUser(user);
}

export async function changePassword(userId: string, currentPassword: string, newPassword: string) {
  const user = await prisma.user.findUnique({ where: { id: userId } });
  if (!user) {
    throw ApiError.notFound('User not found');
  }

  const valid = await verifyPassword(currentPassword, user.passwordHash);
  if (!valid) {
    throw ApiError.badRequest('Current password is incorrect');
  }

  const passwordHash = await hashPassword(newPassword);
  await prisma.user.update({
    where: { id: userId },
    data: { passwordHash },
  });

  return { message: 'Password updated successfully' };
}
