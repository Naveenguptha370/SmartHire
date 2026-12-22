import fs from 'fs';
import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';
import { parseResumeFile } from './resumeParser.service';

export async function uploadAndParseResume(
  candidateProfileId: string,
  file: Express.Multer.File
) {
  const parsed = await parseResumeFile(file.path, file.mimetype);

  const existingCount = await prisma.resume.count({ where: { candidateId: candidateProfileId } });
  const isPrimary = existingCount === 0;

  const resume = await prisma.resume.create({
    data: {
      candidateId: candidateProfileId,
      originalName: file.originalname,
      storedName: file.filename,
      mimeType: file.mimetype,
      fileSize: file.size,
      storagePath: file.path,
      extractedText: parsed.text || 'No readable text extracted from file.',
      isPrimary,
    },
  });

  for (const s of parsed.skills) {
    const skill = await prisma.skill.upsert({
      where: { name: s.name },
      update: { category: s.category },
      create: { name: s.name, category: s.category },
    });
    await prisma.resumeSkill.upsert({
      where: { resumeId_skillId: { resumeId: resume.id, skillId: skill.id } },
      update: { confidence: s.confidence },
      create: { resumeId: resume.id, skillId: skill.id, confidence: s.confidence },
    });
  }

  // Update candidate skillsSummary if currently empty
  const profile = await prisma.candidateProfile.findUnique({ where: { id: candidateProfileId } });
  if (profile && (!profile.skillsSummary || !profile.skillsSummary.trim()) && parsed.skills.length > 0) {
    await prisma.candidateProfile.update({
      where: { id: candidateProfileId },
      data: { skillsSummary: parsed.skills.map((s) => s.name).join(', ') },
    });
  }

  return prisma.resume.findUnique({
    where: { id: resume.id },
    include: { skills: { include: { skill: true } } },
  });
}

export async function listCandidateResumes(candidateProfileId: string) {
  return prisma.resume.findMany({
    where: { candidateId: candidateProfileId },
    orderBy: [{ isPrimary: 'desc' }, { uploadedAt: 'desc' }],
    include: { skills: { include: { skill: true } } },
  });
}

export async function setPrimaryResume(candidateProfileId: string, resumeId: string) {
  const resume = await prisma.resume.findUnique({ where: { id: resumeId } });
  if (!resume || resume.candidateId !== candidateProfileId) {
    throw ApiError.notFound('Resume not found');
  }

  await prisma.$transaction([
    prisma.resume.updateMany({
      where: { candidateId: candidateProfileId },
      data: { isPrimary: false },
    }),
    prisma.resume.update({
      where: { id: resumeId },
      data: { isPrimary: true },
    }),
  ]);

  return prisma.resume.findUnique({
    where: { id: resumeId },
    include: { skills: { include: { skill: true } } },
  });
}

export async function deleteResume(candidateProfileId: string, resumeId: string) {
  const resume = await prisma.resume.findUnique({ where: { id: resumeId } });
  if (!resume || resume.candidateId !== candidateProfileId) {
    throw ApiError.notFound('Resume not found');
  }

  await prisma.resume.delete({ where: { id: resumeId } });
  if (resume.storagePath && fs.existsSync(resume.storagePath)) {
    try {
      fs.unlinkSync(resume.storagePath);
    } catch {
      // Ignore cleanup failures
    }
  }

  if (resume.isPrimary) {
    const nextResume = await prisma.resume.findFirst({
      where: { candidateId: candidateProfileId },
      orderBy: { uploadedAt: 'desc' },
    });
    if (nextResume) {
      await prisma.resume.update({ where: { id: nextResume.id }, data: { isPrimary: true } });
    }
  }

  return { message: 'Resume deleted successfully' };
}

export async function getResumeForAuthorizedUser(resumeId: string, userId: string, role: string, candidateProfileId?: string | null, recruiterProfileId?: string | null) {
  const resume = await prisma.resume.findUnique({
    where: { id: resumeId },
    include: {
      skills: { include: { skill: true } },
      applications: {
        include: { job: { select: { recruiterId: true } } },
      },
    },
  });

  if (!resume) throw ApiError.notFound('Resume not found');

  const isOwner = candidateProfileId && resume.candidateId === candidateProfileId;
  const isAdmin = role === 'ADMIN';
  const isRecruiterOfApplicant =
    role === 'RECRUITER' &&
    recruiterProfileId &&
    resume.applications.some((a) => a.job.recruiterId === recruiterProfileId);

  if (!isOwner && !isAdmin && !isRecruiterOfApplicant) {
    throw ApiError.forbidden('You do not have permission to view this resume');
  }

  return resume;
}
