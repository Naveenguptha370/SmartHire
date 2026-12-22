import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';

export async function listSavedJobs(candidateProfileId: string) {
  return prisma.savedJob.findMany({
    where: { candidateId: candidateProfileId },
    orderBy: { createdAt: 'desc' },
    include: {
      job: {
        include: {
          company: true,
          skills: { include: { skill: true } },
          _count: { select: { applications: true } },
        },
      },
    },
  });
}

export async function saveJob(candidateProfileId: string, jobId: string) {
  const job = await prisma.job.findUnique({ where: { id: jobId } });
  if (!job) {
    throw ApiError.notFound('Job not found');
  }

  return prisma.savedJob.upsert({
    where: { candidateId_jobId: { candidateId: candidateProfileId, jobId } },
    update: {},
    create: { candidateId: candidateProfileId, jobId },
    include: { job: { include: { company: true } } },
  });
}

export async function unsaveJob(candidateProfileId: string, jobId: string) {
  const existing = await prisma.savedJob.findUnique({
    where: { candidateId_jobId: { candidateId: candidateProfileId, jobId } },
  });
  if (!existing) {
    throw ApiError.notFound('Saved job not found');
  }
  await prisma.savedJob.delete({ where: { id: existing.id } });
  return { message: 'Job removed from saved list' };
}
