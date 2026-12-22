import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';

export async function getRecruiterProfile(userId: string) {
  const profile = await prisma.recruiterProfile.findUnique({
    where: { userId },
    include: {
      user: { select: { id: true, fullName: true, email: true, role: true, createdAt: true } },
      company: true,
    },
  });

  if (!profile) {
    throw ApiError.notFound('Recruiter profile not found');
  }
  return profile;
}

export async function updateRecruiterProfile(
  userId: string,
  data: {
    fullName?: string;
    title?: string | null;
    phone?: string | null;
    bio?: string | null;
    linkedinUrl?: string | null;
  }
) {
  const { fullName, ...profileData } = data;
  return prisma.$transaction(async (tx) => {
    if (fullName) {
      await tx.user.update({ where: { id: userId }, data: { fullName } });
    }
    return tx.recruiterProfile.update({
      where: { userId },
      data: profileData,
      include: {
        user: { select: { id: true, fullName: true, email: true, role: true } },
        company: true,
      },
    });
  });
}

export async function getRecruiterDashboardStats(recruiterProfileId: string) {
  const jobs = await prisma.job.findMany({
    where: { recruiterId: recruiterProfileId },
    include: {
      _count: { select: { applications: true, views: true } },
    },
    orderBy: { createdAt: 'desc' },
  });

  const jobIds = jobs.map((j) => j.id);

  const [applications, interviews, recentApplications] = await Promise.all([
    prisma.application.findMany({
      where: { jobId: { in: jobIds } },
      select: { status: true, matchScore: true, appliedAt: true },
    }),
    prisma.interview.findMany({
      where: { application: { jobId: { in: jobIds } } },
      select: { status: true, scheduledAt: true },
    }),
    prisma.application.findMany({
      where: { jobId: { in: jobIds } },
      orderBy: { appliedAt: 'desc' },
      take: 6,
      include: {
        job: { select: { id: true, title: true } },
        candidate: {
          include: { user: { select: { fullName: true, email: true } } },
        },
      },
    }),
  ]);

  const statusBreakdown: Record<string, number> = {
    APPLIED: 0,
    UNDER_REVIEW: 0,
    SHORTLISTED: 0,
    INTERVIEW_SCHEDULED: 0,
    HIRED: 0,
    REJECTED: 0,
    WITHDRAWN: 0,
  };
  for (const app of applications) {
    statusBreakdown[app.status] = (statusBreakdown[app.status] || 0) + 1;
  }

  return {
    stats: {
      totalJobs: jobs.length,
      activeJobs: jobs.filter((j) => j.status === 'PUBLISHED').length,
      totalApplicants: applications.length,
      shortlistedCandidates:
        (statusBreakdown.SHORTLISTED || 0) +
        (statusBreakdown.INTERVIEW_SCHEDULED || 0) +
        (statusBreakdown.HIRED || 0),
      scheduledInterviews: interviews.filter((i) => i.status === 'SCHEDULED' || i.status === 'RESCHEDULED').length,
      completedInterviews: interviews.filter((i) => i.status === 'COMPLETED').length,
      totalViews: jobs.reduce((acc, j) => acc + j.viewsCount, 0),
    },
    statusBreakdown: Object.entries(statusBreakdown).map(([status, count]) => ({ status, count })),
    jobPerformance: jobs.slice(0, 6).map((j) => ({
      id: j.id,
      title: j.title.length > 26 ? `${j.title.slice(0, 26)}...` : j.title,
      applicants: j._count.applications,
      views: j.viewsCount,
      status: j.status,
    })),
    recentApplications,
  };
}
