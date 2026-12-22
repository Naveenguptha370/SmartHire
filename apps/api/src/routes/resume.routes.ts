import { Router, Request, Response, NextFunction } from 'express';
import fs from 'fs';
import { prisma } from '../database/prisma';
import { authenticate, authorize } from '../middleware/auth';
import { resumeUpload } from '../middleware/upload';
import { sendSuccess } from '../utils/response';
import { BadRequestError, ForbiddenError, NotFoundError } from '../utils/errors';
import {
  extractSkillsFromText,
  extractTextFromFile,
  extractYearsExperience,
} from '../services/resumeParser.service';
import { calculateJobMatch } from '../services/aiMatching.service';

const router = Router();

router.get('/', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const resumes = await prisma.resume.findMany({
      where: { userId: req.user!.id },
      orderBy: [{ isPrimary: 'desc' }, { createdAt: 'desc' }],
      include: { resumeSkills: { include: { skill: true } } },
    });
    return sendSuccess(
      res,
      resumes.map((r) => ({
        ...r,
        skills: r.resumeSkills.map((rs) => ({ name: rs.skill.name, confidence: rs.confidence })),
      }))
    );
  } catch (err) {
    next(err);
  }
});

router.post(
  '/upload',
  authenticate,
  authorize('CANDIDATE'),
  resumeUpload.single('file'),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const file = req.file;
      if (!file) {
        throw BadRequestError('Please attach a PDF, DOCX, or TXT resume file');
      }

      let extractedText = '';
      try {
        extractedText = await extractTextFromFile(file.path, file.mimetype);
      } catch {
        extractedText = '';
      }

      if (!extractedText) {
        extractedText = `Uploaded resume file: ${file.originalname}`;
      }

      const extractedSkills = extractSkillsFromText(extractedText);
      const years = extractYearsExperience(extractedText);
      const existingCount = await prisma.resume.count({ where: { userId: req.user!.id } });
      const title =
        typeof req.body.title === 'string' && req.body.title.trim()
          ? req.body.title.trim()
          : file.originalname.replace(/\.[^.]+$/, '');

      const resume = await prisma.resume.create({
        data: {
          userId: req.user!.id,
          title,
          fileName: file.originalname,
          storedPath: file.path,
          mimeType: file.mimetype,
          fileSize: file.size,
          extractedText,
          experienceYears: years,
          summary: extractedText.slice(0, 260),
          isPrimary: existingCount === 0,
        },
      });

      for (const s of extractedSkills) {
        const skill = await prisma.skill.upsert({
          where: { name: s.name },
          update: {},
          create: { name: s.name, category: 'TECHNICAL' },
        });
        await prisma.resumeSkill.upsert({
          where: { resumeId_skillId: { resumeId: resume.id, skillId: skill.id } },
          update: { confidence: s.confidence },
          create: { resumeId: resume.id, skillId: skill.id, confidence: s.confidence },
        });
      }

      const full = await prisma.resume.findUnique({
        where: { id: resume.id },
        include: { resumeSkills: { include: { skill: true } } },
      });

      return sendSuccess(
        res,
        {
          ...full,
          skills: full?.resumeSkills.map((rs) => ({ name: rs.skill.name, confidence: rs.confidence })) || [],
        },
        'Resume uploaded and parsed successfully',
        201
      );
    } catch (err) {
      next(err);
    }
  }
);

router.patch('/:id/primary', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const resume = await prisma.resume.findUnique({ where: { id: req.params.id } });
    if (!resume) throw NotFoundError('Resume not found');
    if (resume.userId !== req.user!.id) throw ForbiddenError('Access denied');

    await prisma.$transaction([
      prisma.resume.updateMany({ where: { userId: req.user!.id }, data: { isPrimary: false } }),
      prisma.resume.update({ where: { id: resume.id }, data: { isPrimary: true } }),
    ]);

    return sendSuccess(res, { id: resume.id, isPrimary: true }, 'Primary resume updated');
  } catch (err) {
    next(err);
  }
});

router.delete('/:id', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const resume = await prisma.resume.findUnique({ where: { id: req.params.id } });
    if (!resume) throw NotFoundError('Resume not found');
    if (resume.userId !== req.user!.id) throw ForbiddenError('Access denied');

    await prisma.resume.delete({ where: { id: resume.id } });
    if (resume.storedPath && fs.existsSync(resume.storedPath)) {
      try {
        fs.unlinkSync(resume.storedPath);
      } catch {
        // Ignore file delete errors
      }
    }
    return sendSuccess(res, null, 'Resume deleted');
  } catch (err) {
    next(err);
  }
});

router.post('/match/:jobId', authenticate, authorize('CANDIDATE'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const job = await prisma.job.findUnique({
      where: { id: req.params.jobId },
      include: { jobSkills: { include: { skill: true } } },
    });
    if (!job) throw NotFoundError('Job not found');

    const resumeId = typeof req.body?.resumeId === 'string' ? req.body.resumeId : undefined;
    const resume = resumeId
      ? await prisma.resume.findFirst({
          where: { id: resumeId, userId: req.user!.id },
          include: { resumeSkills: { include: { skill: true } } },
        })
      : await prisma.resume.findFirst({
          where: { userId: req.user!.id },
          orderBy: [{ isPrimary: 'desc' }, { createdAt: 'desc' }],
          include: { resumeSkills: { include: { skill: true } } },
        });

    const profile = await prisma.candidateProfile.findUnique({ where: { userId: req.user!.id } });
    const skills = [
      ...(resume?.resumeSkills.map((rs) => rs.skill.name) || []),
      ...(profile?.skillsText ? profile.skillsText.split(',').map((s) => s.trim()) : []),
    ].filter(Boolean);

    const result = await calculateJobMatch(
      {
        resumeText: resume?.extractedText || profile?.skillsText || profile?.bio || '',
        skills,
        experienceYears: resume?.experienceYears ?? profile?.yearsExperience ?? 0,
      },
      {
        title: job.title,
        description: job.description,
        requirements: job.requirements,
        experienceMin: job.experienceMin,
        experienceMax: job.experienceMax,
        skills: job.jobSkills.map((js) => ({
          name: js.skill.name,
          isRequired: js.isRequired,
          weight: js.weight,
        })),
      }
    );

    return sendSuccess(res, result);
  } catch (err) {
    next(err);
  }
});

export default router;
