import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';
import { createNotification } from './notification.service';

export async function scheduleInterview(
  recruiterProfileId: string,
  role: string,
  input: {
    applicationId: string;
    scheduledAt: string;
    durationMins?: number;
    type: 'ONLINE' | 'OFFLINE';
    meetingLink?: string | null;
    location?: string | null;
    interviewer?: string | null;
  }
) {
  const application = await prisma.application.findUnique({
    where: { id: input.applicationId },
    include: {
      job: { include: { company: true } },
      candidate: { include: { user: { select: { id: true, fullName: true } } } },
    },
  });

  if (!application) throw ApiError.notFound('Application not found');
  if (role !== 'ADMIN' && application.job.recruiterId !== recruiterProfileId) {
    throw ApiError.forbidden('You can only schedule interviews for your own job applicants');
  }

  const interviewDate = new Date(input.scheduledAt);
  if (Number.isNaN(interviewDate.getTime())) {
    throw ApiError.badRequest('Invalid interview date and time');
  }

  const interview = await prisma.$transaction(async (tx) => {
    const created = await tx.interview.create({
      data: {
        applicationId: application.id,
        scheduledAt: interviewDate,
        durationMins: input.durationMins || 45,
        type: input.type,
        meetingLink: input.meetingLink || null,
        location: input.location || null,
        interviewer: input.interviewer || null,
        status: 'SCHEDULED',
      },
    });

    await tx.application.update({
      where: { id: application.id },
      data: { status: 'INTERVIEW_SCHEDULED' },
    });

    return created;
  });

  await createNotification({
    userId: application.candidate.user.id,
    type: 'INTERVIEW',
    title: 'Interview Scheduled',
    message: `Your ${input.type.toLowerCase()} interview for ${application.job.title} at ${application.job.company.name} is scheduled for ${interviewDate.toLocaleString()}.`,
    link: '/candidate/applications',
  });

  return interview;
}

export async function listInterviewsForRecruiter(recruiterProfileId: string) {
  return prisma.interview.findMany({
    where: { application: { job: { recruiterId: recruiterProfileId } } },
    orderBy: { scheduledAt: 'asc' },
    include: {
      application: {
        include: {
          job: { select: { id: true, title: true } },
          candidate: { include: { user: { select: { fullName: true, email: true } } } },
        },
      },
    },
  });
}

export async function listInterviewsForCandidate(candidateProfileId: string) {
  return prisma.interview.findMany({
    where: { application: { candidateId: candidateProfileId } },
    orderBy: { scheduledAt: 'asc' },
    include: {
      application: {
        include: {
          job: { include: { company: true } },
        },
      },
    },
  });
}

export async function updateInterview(
  interviewId: string,
  recruiterProfileId: string,
  role: string,
  data: {
    scheduledAt?: string;
    durationMins?: number;
    type?: 'ONLINE' | 'OFFLINE';
    meetingLink?: string | null;
    location?: string | null;
    status?: string;
    interviewer?: string | null;
    feedback?: string | null;
    rating?: number | null;
  }
) {
  const existing = await prisma.interview.findUnique({
    where: { id: interviewId },
    include: {
      application: {
        include: {
          job: { select: { recruiterId: true, title: true } },
          candidate: { include: { user: { select: { id: true } } } },
        },
      },
    },
  });

  if (!existing) throw ApiError.notFound('Interview not found');
  if (role !== 'ADMIN' && existing.application.job.recruiterId !== recruiterProfileId) {
    throw ApiError.forbidden('You can only update interviews for your own job applicants');
  }

  const updated = await prisma.interview.update({
    where: { id: interviewId },
    data: {
      ...data,
      ...(data.scheduledAt ? { scheduledAt: new Date(data.scheduledAt) } : {}),
    },
  });

  await createNotification({
    userId: existing.application.candidate.user.id,
    type: 'INTERVIEW',
    title: 'Interview Updated',
    message: `Your interview for ${existing.application.job.title} has been updated (Status: ${updated.status}).`,
    link: '/candidate/applications',
  });

  return updated;
}
