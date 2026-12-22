import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';

export function computeProfileCompletion(profile: {
  headline?: string | null;
  bio?: string | null;
  phone?: string | null;
  location?: string | null;
  experienceYears?: number;
  education?: string | null;
  skillsSummary?: string | null;
  linkedinUrl?: string | null;
  githubUrl?: string | null;
  resumesCount: number;
}): number {
  const checks = [
    Boolean(profile.headline),
    Boolean(profile.bio),
    Boolean(profile.phone),
    Boolean(profile.location),
    typeof profile.experienceYears === 'number' && profile.experienceYears >= 0,
    Boolean(profile.education),
    Boolean(profile.skillsSummary),
    Boolean(profile.linkedinUrl || profile.githubUrl),
    profile.resumesCount > 0,
  ];
  const completed = checks.filter(Boolean).length;
  return Math.round((completed / checks.length) * 100);
}

export async function getCandidateProfile(userId: string) {
  const profile = await prisma.candidateProfile.findUnique({
    where: { userId },
    include: {
      user: { select: { id: true, fullName: true, email: true, role: true, createdAt: true } },
      resumes: {
        orderBy: { uploadedAt: 'desc' },
        include: { skills: { include: { skill: true } } },
      },
    },
  });

  if (!profile) {
    throw ApiError.notFound('Candidate profile not found');
  }

  return {
    ...profile,
    completionPercentage: computeProfileCompletion({
      ...profile,
      resumesCount: profile.resumes.length,
    }),
  };
}

export async function updateCandidateProfile(
  userId: string,
  data: {
    fullName?: string;
    headline?: string | null;
    bio?: string | null;
    phone?: string | null;
    location?: string | null;
    experienceYears?: number;
    education?: string | null;
    linkedinUrl?: string | null;
    githubUrl?: string | null;
    portfolioUrl?: string | null;
    expectedSalary?: number | null;
    availability?: string | null;
    preferredType?: string | null;
    skillsSummary?: string | null;
  }
) {
  const { fullName, ...profileData } = data;

  const updated = await prisma.$transaction(async (tx) => {
    if (fullName) {
      await tx.user.update({ where: { id: userId }, data: { fullName } });
    }
    return tx.candidateProfile.update({
      where: { userId },
      data: profileData,
      include: {
        user: { select: { id: true, fullName: true, email: true, role: true } },
        resumes: { select: { id: true } },
      },
    });
  });

  return {
    ...updated,
    completionPercentage: computeProfileCompletion({
      ...updated,
      resumesCount: updated.resumes.length,
    }),
  };
}

export async function getCandidateDashboardStats(userId: string) {
  const profile = await prisma.candidateProfile.findUnique({
    where: { userId },
    include: { resumes: { select: { id: true, isPrimary: true } } },
  });

  if (!profile) {
    throw ApiError.notFound('Candidate profile not found');
  }

  const [applications, savedJobsCount, unreadNotifications, recentApplications] = await Promise.all([
    prisma.application.findMany({
      where: { candidateId: profile.id },
      select: { status: true, appliedAt: true },
    }),
    prisma.savedJob.count({ where: { candidateId: profile.id } }),
    prisma.notification.count({ where: { userId, isRead: false } }),
    prisma.application.findMany({
      where: { candidateId: profile.id },
      orderBy: { updatedAt: 'desc' },
      take: 5,
      include: {
        job: {
          select: {
            id: true,
            title: true,
            location: true,
            employmentType: true,
            company: { select: { name: true, logoUrl: true } },
          },
        },
        interviews: {
          orderBy: { scheduledAt: 'asc' },
          where: { status: { in: ['SCHEDULED', 'RESCHEDULED'] } },
          take: 1,
        },
      },
    }),
  ]);

  const countByStatus = (statuses: string[]) =>
    applications.filter((a) => statuses.includes(a.status)).length;

  return {
    stats: {
      totalApplications: applications.length,
      pendingApplications: countByStatus(['APPLIED', 'UNDER_REVIEW']),
      shortlistedApplications: countByStatus(['SHORTLISTED', 'INTERVIEW_SCHEDULED', 'HIRED']),
      rejectedApplications: countByStatus(['REJECTED']),
      savedJobs: savedJobsCount,
      unreadNotifications,
      resumesCount: profile.resumes.length,
      profileCompletion: computeProfileCompletion({
        ...profile,
        resumesCount: profile.resumes.length,
      }),
    },
    recentApplications,
  };
}
