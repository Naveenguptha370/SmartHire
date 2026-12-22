import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';
import { sanitizeUser } from '../utils/sanitize';

export async function getAdminAnalytics() {
  const [
    totalUsers,
    totalCandidates,
    totalRecruiters,
    totalCompanies,
    totalJobs,
    activeJobs,
    flaggedJobs,
    totalApplications,
    totalInterviews,
    jobsByType,
    applicationsByStatus,
    recentAuditLogs,
  ] = await Promise.all([
    prisma.user.count(),
    prisma.user.count({ where: { role: 'CANDIDATE' } }),
    prisma.user.count({ where: { role: 'RECRUITER' } }),
    prisma.company.count(),
    prisma.job.count(),
    prisma.job.count({ where: { status: 'PUBLISHED' } }),
    prisma.job.count({ where: { status: 'FLAGGED' } }),
    prisma.application.count(),
    prisma.interview.count(),
    prisma.job.groupBy({ by: ['employmentType'], _count: { id: true } }),
    prisma.application.groupBy({ by: ['status'], _count: { id: true } }),
    prisma.auditLog.findMany({
      orderBy: { createdAt: 'desc' },
      take: 10,
      include: { user: { select: { fullName: true, email: true, role: true } } },
    }),
  ]);

  return {
    stats: {
      totalUsers,
      totalCandidates,
      totalRecruiters,
      totalCompanies,
      totalJobs,
      activeJobs,
      flaggedJobs,
      totalApplications,
      totalInterviews,
    },
    jobsByType: jobsByType.map((g) => ({ type: g.employmentType, count: g._count.id })),
    applicationsByStatus: applicationsByStatus.map((g) => ({ status: g.status, count: g._count.id })),
    recentAuditLogs,
  };
}

export async function listUsers(role?: string, search?: string) {
  const users = await prisma.user.findMany({
    where: {
      ...(role ? { role } : {}),
      ...(search
        ? {
            OR: [
              { fullName: { contains: search } },
              { email: { contains: search } },
            ],
          }
        : {}),
    },
    orderBy: { createdAt: 'desc' },
    include: {
      candidateProfile: { select: { location: true, experienceYears: true, _count: { select: { applications: true } } } },
      recruiterProfile: { select: { title: true, company: { select: { name: true } }, _count: { select: { jobs: true } } } },
    },
  });

  return users.map(sanitizeUser);
}

export async function updateUserStatus(
  adminUserId: string,
  targetUserId: string,
  data: { isActive?: boolean; isSuspended?: boolean; role?: string }
) {
  const target = await prisma.user.findUnique({ where: { id: targetUserId } });
  if (!target) throw ApiError.notFound('User not found');

  const updated = await prisma.user.update({
    where: { id: targetUserId },
    data,
  });

  await prisma.auditLog.create({
    data: {
      userId: adminUserId,
      action: 'USER_UPDATED',
      entityType: 'USER',
      entityId: targetUserId,
      details: JSON.stringify(data),
    },
  });

  return sanitizeUser(updated);
}

export async function listAllJobsForAdmin() {
  return prisma.job.findMany({
    orderBy: { createdAt: 'desc' },
    include: {
      company: { select: { name: true } },
      recruiter: { select: { user: { select: { fullName: true, email: true } } } },
      _count: { select: { applications: true } },
    },
  });
}

export async function moderateJob(
  adminUserId: string,
  jobId: string,
  status: string,
  reason?: string
) {
  const job = await prisma.job.findUnique({ where: { id: jobId } });
  if (!job) throw ApiError.notFound('Job not found');

  const updated = await prisma.job.update({
    where: { id: jobId },
    data: { status },
  });

  await prisma.auditLog.create({
    data: {
      userId: adminUserId,
      action: 'JOB_MODERATED',
      entityType: 'JOB',
      entityId: jobId,
      details: `Status set to ${status}${reason ? ` - Reason: ${reason}` : ''}`,
    },
  });

  return updated;
}

export async function listAllApplicationsForAdmin() {
  return prisma.application.findMany({
    orderBy: { appliedAt: 'desc' },
    take: 50,
    include: {
      job: { select: { title: true, company: { select: { name: true } } } },
      candidate: { select: { user: { select: { fullName: true, email: true } } } },
    },
  });
}

export async function listAuditLogs(entityType?: string, limit = 50) {
  return prisma.auditLog.findMany({
    where: entityType ? { entityType } : undefined,
    orderBy: { createdAt: 'desc' },
    take: Math.min(200, Math.max(1, limit)),
    include: {
      user: { select: { fullName: true, email: true, role: true } },
    },
  });
}
