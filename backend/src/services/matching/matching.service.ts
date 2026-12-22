import { prisma } from '../../database/prisma';
import { env } from '../../config/env';
import { ApiError } from '../../utils/apiError';
import { LocalDeterministicMatcher } from './localMatcher';
import { ExternalAIMatcher } from './externalMatcher';
import { MatchingProvider, MatchResult } from './matching.interface';

function getProvider(): MatchingProvider {
  if (env.aiProvider === 'openai' && env.openaiApiKey) {
    return new ExternalAIMatcher('openai');
  }
  if (env.aiProvider === 'gemini' && env.geminiApiKey) {
    return new ExternalAIMatcher('gemini');
  }
  return new LocalDeterministicMatcher();
}

export async function calculateJobMatchForCandidate(
  candidateProfileId: string,
  jobId: string,
  resumeId?: string | null
): Promise<MatchResult> {
  const [candidate, job] = await Promise.all([
    prisma.candidateProfile.findUnique({
      where: { id: candidateProfileId },
      include: {
        resumes: {
          orderBy: [{ isPrimary: 'desc' }, { uploadedAt: 'desc' }],
          include: { skills: { include: { skill: true } } },
        },
      },
    }),
    prisma.job.findUnique({
      where: { id: jobId },
      include: { skills: { include: { skill: true } } },
    }),
  ]);

  if (!candidate) throw ApiError.notFound('Candidate profile not found');
  if (!job) throw ApiError.notFound('Job not found');

  const selectedResume = resumeId
    ? candidate.resumes.find((r) => r.id === resumeId) || candidate.resumes[0]
    : candidate.resumes[0];

  const resumeSkills = selectedResume ? selectedResume.skills.map((rs) => rs.skill.name) : [];
  const profileSkills = candidate.skillsSummary
    ? candidate.skillsSummary.split(',').map((s) => s.trim()).filter(Boolean)
    : [];

  const provider = getProvider();
  return provider.computeMatch(
    {
      resumeText: selectedResume?.extractedText || candidate.bio || '',
      candidateSkills: Array.from(new Set([...resumeSkills, ...profileSkills])),
      experienceYears: candidate.experienceYears,
      headline: candidate.headline,
    },
    {
      title: job.title,
      description: job.description,
      requirements: job.requirements,
      requiredSkills: job.skills.map((js) => js.skill.name),
      experienceMin: job.experienceMin,
      experienceMax: job.experienceMax,
    }
  );
}

export async function getRecommendedJobsForCandidate(candidateProfileId: string, limit = 6) {
  const candidate = await prisma.candidateProfile.findUnique({
    where: { id: candidateProfileId },
    include: {
      resumes: {
        orderBy: [{ isPrimary: 'desc' }, { uploadedAt: 'desc' }],
        take: 1,
        include: { skills: { include: { skill: true } } },
      },
      applications: { select: { jobId: true } },
    },
  });

  if (!candidate) throw ApiError.notFound('Candidate profile not found');

  const appliedJobIds = new Set(candidate.applications.map((a) => a.jobId));
  const jobs = await prisma.job.findMany({
    where: { status: 'PUBLISHED' },
    include: {
      company: true,
      skills: { include: { skill: true } },
      _count: { select: { applications: true } },
    },
    orderBy: { createdAt: 'desc' },
    take: 40,
  });

  const resume = candidate.resumes[0];
  const candidateSkills = Array.from(
    new Set([
      ...(resume ? resume.skills.map((s) => s.skill.name) : []),
      ...(candidate.skillsSummary
        ? candidate.skillsSummary.split(',').map((s) => s.trim()).filter(Boolean)
        : []),
    ])
  );

  const provider = getProvider();
  const scored = await Promise.all(
    jobs
      .filter((job) => !appliedJobIds.has(job.id))
      .map(async (job) => {
        const match = await provider.computeMatch(
          {
            resumeText: resume?.extractedText || candidate.bio || '',
            candidateSkills,
            experienceYears: candidate.experienceYears,
            headline: candidate.headline,
          },
          {
            title: job.title,
            description: job.description,
            requirements: job.requirements,
            requiredSkills: job.skills.map((js) => js.skill.name),
            experienceMin: job.experienceMin,
            experienceMax: job.experienceMax,
          }
        );
        return { job, match };
      })
  );

  return scored
    .sort((a, b) => b.match.overallScore - a.match.overallScore)
    .slice(0, limit);
}

export async function analyzeJobDescription(description: string, title = '') {
  const { extractSkillsFromText } = await import('../../utils/skillCatalog');
  const extracted = extractSkillsFromText(`${title} ${description}`);
  return {
    provider: env.aiProvider === 'openai' || env.aiProvider === 'gemini' ? env.aiProvider : 'local',
    extractedSkills: extracted,
    skillCount: extracted.length,
  };
}
