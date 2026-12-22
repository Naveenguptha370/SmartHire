import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';
import { calculateJobMatchForCandidate } from './matching/matching.service';
import { createNotification } from './notification.service';

export async function applyForJob(
  candidateProfileId: string,
  candidateUserId: string,
  candidateName: string,
  input: {
    jobId: string;
    resumeId?: string | null;
    coverLetter?: string | null;
  }
) {
  const job = await prisma.job.findUnique({
    where: { id: input.jobId },
    include: {
      company: true,
      recruiter: { select: { userId: true } },
    },
  });

  if (!job) throw ApiError.notFound('Job not found');
  if (job.status !== 'PUBLISHED') {
    throw ApiError.badRequest('This job is no longer accepting applications');
  }

  const existing = await prisma.application.findUnique({
    where: { jobId_candidateId: { jobId: input.jobId, candidateId: candidateProfileId } },
  });
  if (existing) {
    throw ApiError.conflict('You have already applied for this job');
  }

  let selectedResumeId = input.resumeId || null;
  if (selectedResumeId) {
    const resume = await prisma.resume.findUnique({ where: { id: selectedResumeId } });
    if (!resume || resume.candidateId !== candidateProfileId) {
      throw ApiError.badRequest('Selected resume does not belong to you');
    }
  } else {
    const primary = await prisma.resume.findFirst({
      where: { candidateId: candidateProfileId },
      orderBy: [{ isPrimary: 'desc' }, { uploadedAt: 'desc' }],
    });
    selectedResumeId = primary?.id ?? null;
  }

  const match = await calculateJobMatchForCandidate(candidateProfileId, job.id, selectedResumeId);

  const application = await prisma.application.create({
    data: {
      jobId: job.id,
      candidateId: candidateProfileId,
      resumeId: selectedResumeId,
      coverLetter: input.coverLetter || null,
      status: 'APPLIED',
      matchScore: match.overallScore,
      matchingDetails: JSON.stringify(match),
    },
    include: {
      job: { include: { company: true } },
      resume: { select: { id: true, originalName: true } },
    },
  });

  // Notify candidate and recruiter
  await Promise.all([
    createNotification({
      userId: candidateUserId,
      type: 'APPLICATION',
      title: 'Application Submitted',
      message: `Your application for ${job.title} at ${job.company.name} was submitted (${match.overallScore}% match).`,
      link: '/candidate/applications',
    }),
    createNotification({
      userId: job.recruiter.userId,
      type: 'APPLICATION',
      title: 'New Applicant Received',
      message: `${candidateName} applied for ${job.title} (${match.overallScore}% match score).`,
      link: '/recruiter/applicants',
    }),
  ]);

  return { application, match };
}

export async function listCandidateApplications(candidateProfileId: string) {
  return prisma.application.findMany({
    where: { candidateId: candidateProfileId },
    orderBy: { appliedAt: 'desc' },
    include: {
      job: {
        include: {
          company: true,
          skills: { include: { skill: true } },
        },
      },
      resume: { select: { id: true, originalName: true } },
      interviews: { orderBy: { scheduledAt: 'asc' } },
    },
  });
}

export async function withdrawApplication(candidateProfileId: string, applicationId: string) {
  const application = await prisma.application.findUnique({ where: { id: applicationId } });
  if (!application || application.candidateId !== candidateProfileId) {
    throw ApiError.notFound('Application not found');
  }
  if (['HIRED', 'REJECTED', 'WITHDRAWN'].includes(application.status)) {
    throw ApiError.badRequest(`Cannot withdraw an application with status ${application.status}`);
  }

  return prisma.application.update({
    where: { id: applicationId },
    data: { status: 'WITHDRAWN' },
  });
}

export async function listRecruiterApplicants(recruiterProfileId: string, jobId?: string) {
  return prisma.application.findMany({
    where: {
      job: {
        recruiterId: recruiterProfileId,
        ...(jobId ? { id: jobId } : {}),
      },
    },
    orderBy: [{ matchScore: 'desc' }, { appliedAt: 'desc' }],
    include: {
      job: { select: { id: true, title: true, location: true, employmentType: true } },
      candidate: {
        include: {
          user: { select: { id: true, fullName: true, email: true } },
        },
      },
      resume: {
        select: {
          id: true,
          originalName: true,
          extractedText: true,
          skills: { include: { skill: true } },
        },
      },
      interviews: { orderBy: { scheduledAt: 'desc' } },
    },
  });
}

export async function updateApplicationStatus(
  applicationId: string,
  recruiterProfileId: string,
  role: string,
  status: string,
  recruiterNotes?: string | null
) {
  const application = await prisma.application.findUnique({
    where: { id: applicationId },
    include: {
      job: { include: { company: true } },
      candidate: { include: { user: { select: { id: true, fullName: true } } } },
    },
  });

  if (!application) throw ApiError.notFound('Application not found');
  if (role !== 'ADMIN' && application.job.recruiterId !== recruiterProfileId) {
    throw ApiError.forbidden('You can only manage applicants for your own jobs');
  }

  const updated = await prisma.application.update({
    where: { id: applicationId },
    data: {
      status,
      ...(recruiterNotes !== undefined ? { recruiterNotes } : {}),
    },
    include: {
      job: { select: { id: true, title: true } },
      candidate: { include: { user: { select: { fullName: true, email: true } } } },
    },
  });

  await createNotification({
    userId: application.candidate.user.id,
    type: 'STATUS_CHANGE',
    title: 'Application Status Updated',
    message: `Your application for ${application.job.title} at ${application.job.company.name} is now ${status.replace(/_/g, ' ')}.`,
    link: '/candidate/applications',
  });

  return updated;
}
