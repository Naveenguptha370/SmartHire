import { Router, Request, Response, NextFunction } from 'express';
import { prisma } from '../database/prisma';
import { authenticate, authorize } from '../middleware/auth';
import { sendSuccess } from '../utils/response';
import { sanitizeUser } from '../utils/pagination';
import { BadRequestError, NotFoundError } from '../utils/errors';

const router = Router();

// Candidate dashboard analytics
router.get('/candidate', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const userId = req.user!.id;
    const [applications, savedJobsCount, resumesCount, user, recentNotifications] = await Promise.all([
      prisma.application.findMany({
        where: { candidateId: userId },
        include: { job: { include: { company: true } }, interviews: true },
        orderBy: { createdAt: 'desc' },
      }),
      prisma.savedJob.count({ where: { userId } }),
      prisma.resume.count({ where: { userId } }),
      prisma.user.findUnique({ where: { id: userId }, include: { candidateProfile: true } }),
      prisma.notification.findMany({ where: { userId }, orderBy: { createdAt: 'desc' }, take: 5 }),
    ]);

    const statusCounts: Record<string, number> = {};
    for (const app of applications) {
      statusCounts[app.status] = (statusCounts[app.status] || 0) + 1;
    }

    const checks = [
      Boolean(user?.fullName),
      Boolean(user?.phone),
      Boolean(user?.candidateProfile?.headline),
      Boolean(user?.candidateProfile?.bio),
      Boolean(user?.candidateProfile?.location),
      Boolean(user?.candidateProfile?.currentTitle),
      Boolean(user?.candidateProfile?.education),
      Boolean(user?.candidateProfile?.skillsText),
      resumesCount > 0,
    ];
    const profileCompletion = Math.round((checks.filter(Boolean).length / checks.length) * 100);

    return sendSuccess(res, {
      stats: {
        totalApplications: applications.length,
        pendingApplications: (statusCounts.APPLIED || 0) + (statusCounts.UNDER_REVIEW || 0),
        shortlistedApplications: (statusCounts.SHORTLISTED || 0) + (statusCounts.INTERVIEW_SCHEDULED || 0),
        rejectedApplications: statusCounts.REJECTED || 0,
        savedJobs: savedJobsCount,
        resumesUploaded: resumesCount,
        profileCompletion,
      },
      statusBreakdown: Object.entries(statusCounts).map(([status, count]) => ({ status, count })),
      recentApplications: applications.slice(0, 5),
      recentActivity: recentNotifications,
    });
  } catch (err) {
    next(err);
  }
});

// Recruiter dashboard analytics
router.get('/recruiter', authenticate, authorize('RECRUITER'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const recruiter = await prisma.recruiterProfile.findUnique({
      where: { userId: req.user!.id },
      include: { company: true },
    });

    if (!recruiter) {
      return sendSuccess(res, {
        stats: { activeJobs: 0, totalJobs: 0, totalApplicants: 0, shortlisted: 0, interviewsScheduled: 0 },
        jobPerformance: [],
        recentApplications: [],
        applicationStatusBreakdown: [],
      });
    }

    const [jobs, applications, interviews] = await Promise.all([
      prisma.job.findMany({
        where: { recruiterId: recruiter.id },
        include: { _count: { select: { applications: true } } },
        orderBy: { createdAt: 'desc' },
      }),
      prisma.application.findMany({
        where: { job: { recruiterId: recruiter.id } },
        include: {
          job: true,
          candidate: { select: { id: true, fullName: true, email: true } },
        },
        orderBy: { createdAt: 'desc' },
      }),
      prisma.interview.findMany({
        where: { application: { job: { recruiterId: recruiter.id } } },
      }),
    ]);

    const statusCounts: Record<string, number> = {};
    for (const app of applications) {
      statusCounts[app.status] = (statusCounts[app.status] || 0) + 1;
    }

    return sendSuccess(res, {
      company: recruiter.company,
      stats: {
        activeJobs: jobs.filter((j) => j.status === 'PUBLISHED').length,
        totalJobs: jobs.length,
        totalApplicants: applications.length,
        shortlisted: (statusCounts.SHORTLISTED || 0) + (statusCounts.INTERVIEW_SCHEDULED || 0) + (statusCounts.HIRED || 0),
        interviewsScheduled: interviews.filter((i) => i.status === 'SCHEDULED').length,
      },
      jobPerformance: jobs.slice(0, 6).map((j) => ({
        title: j.title.length > 22 ? j.title.slice(0, 22) + '…' : j.title,
        applicants: j._count.applications,
        views: j.viewsCount,
      })),
      applicationStatusBreakdown: Object.entries(statusCounts).map(([status, count]) => ({ status, count })),
      recentApplications: applications.slice(0, 6),
    });
  } catch (err) {
    next(err);
  }
});

// Admin platform overview
router.get('/admin', authenticate, authorize('ADMIN'), async (_req: Request, res: Response, next: NextFunction) => {
  try {
    const [
      totalUsers,
      totalCandidates,
      totalRecruiters,
      totalJobs,
      activeJobs,
      totalApplications,
      totalCompanies,
      jobsByType,
      recentAuditLogs,
    ] = await Promise.all([
      prisma.user.count(),
      prisma.user.count({ where: { role: 'CANDIDATE' } }),
      prisma.user.count({ where: { role: 'RECRUITER' } }),
      prisma.job.count(),
      prisma.job.count({ where: { status: 'PUBLISHED' } }),
      prisma.application.count(),
      prisma.company.count(),
      prisma.job.groupBy({ by: ['employmentType'], _count: { _all: true } }),
      prisma.auditLog.findMany({
        orderBy: { createdAt: 'desc' },
        take: 10,
        include: { user: { select: { fullName: true, email: true, role: true } } },
      }),
    ]);

    return sendSuccess(res, {
      stats: {
        totalUsers,
        totalCandidates,
        totalRecruiters,
        totalJobs,
        activeJobs,
        totalApplications,
        totalCompanies,
      },
      jobsByType: jobsByType.map((g) => ({ type: g.employmentType, count: g._count._all })),
      roleDistribution: [
        { role: 'CANDIDATE', count: totalCandidates },
        { role: 'RECRUITER', count: totalRecruiters },
        { role: 'ADMIN', count: Math.max(0, totalUsers - totalCandidates - totalRecruiters) },
      ],
      recentAuditLogs,
    });
  } catch (err) {
    next(err);
  }
});

// Admin: list users
router.get('/admin/users', authenticate, authorize('ADMIN'), async (_req: Request, res: Response, next: NextFunction) => {
  try {
    const users = await prisma.user.findMany({
      orderBy: { createdAt: 'desc' },
      include: {
        candidateProfile: { select: { currentTitle: true, location: true } },
        recruiterProfile: { select: { designation: true, company: { select: { name: true } } } },
        _count: { select: { applications: true, resumes: true } },
      },
    });
    return sendSuccess(res, users.map(sanitizeUser));
  } catch (err) {
    next(err);
  }
});

// Admin: toggle user active/suspended
router.patch('/admin/users/:id/status', authenticate, authorize('ADMIN'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const user = await prisma.user.findUnique({ where: { id: req.params.id } });
    if (!user) throw NotFoundError('User not found');
    if (user.role === 'ADMIN') throw BadRequestError('Cannot suspend an administrator account');

    const isSuspended = Boolean(req.body.isSuspended);
    const updated = await prisma.user.update({
      where: { id: user.id },
      data: { isSuspended, isActive: !isSuspended },
    });

    await prisma.auditLog.create({
      data: {
        userId: req.user!.id,
        action: isSuspended ? 'USER_SUSPENDED' : 'USER_RESTORED',
        entityType: 'USER',
        entityId: user.id,
        details: `${user.email} status changed`,
      },
    });

    return sendSuccess(res, sanitizeUser(updated), 'User status updated');
  } catch (err) {
    next(err);
  }
});

// Admin: list all jobs for moderation
router.get('/admin/jobs', authenticate, authorize('ADMIN'), async (_req: Request, res: Response, next: NextFunction) => {
  try {
    const jobs = await prisma.job.findMany({
      orderBy: { createdAt: 'desc' },
      include: {
        company: true,
        recruiter: { include: { user: { select: { fullName: true, email: true } } } },
        _count: { select: { applications: true } },
      },
    });
    return sendSuccess(res, jobs);
  } catch (err) {
    next(err);
  }
});

export default router;
