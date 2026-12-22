import { env } from '../config/env';
import { extractKeywords, extractSkillsFromText } from './resumeParser.service';

export interface MatchCandidateInput {
  resumeText: string;
  skills: string[];
  experienceYears: number;
}

export interface MatchJobInput {
  title: string;
  description: string;
  requirements?: string | null;
  experienceMin: number;
  experienceMax?: number | null;
  skills: Array<{ name: string; isRequired?: boolean; weight?: number }>;
}

export interface MatchResult {
  overallScore: number;
  skillScore: number;
  experienceScore: number;
  requirementScore: number;
  keywordScore: number;
  matchingSkills: string[];
  missingSkills: string[];
  suggestions: string[];
  provider: string;
  isFallback: boolean;
  explanation: string;
}

export interface AIProvider {
  readonly name: string;
  matchResumeToJob(candidate: MatchCandidateInput, job: MatchJobInput): Promise<MatchResult>;
}

export class LocalDeterministicAIProvider implements AIProvider {
  public readonly name = 'local-deterministic-v1';

  async matchResumeToJob(candidate: MatchCandidateInput, job: MatchJobInput): Promise<MatchResult> {
    const candidateSkillSet = new Set(
      [
        ...candidate.skills.map((s) => s.toLowerCase().trim()),
        ...extractSkillsFromText(candidate.resumeText).map((s) => s.name.toLowerCase()),
      ].filter(Boolean)
    );

    const jobSkills =
      job.skills.length > 0
        ? job.skills
        : extractSkillsFromText(`${job.title} ${job.description} ${job.requirements || ''}`).map((s) => ({
            name: s.name,
            isRequired: true,
            weight: 1,
          }));

    // 1. Skill compatibility (55% weight)
    let totalWeight = 0;
    let matchedWeight = 0;
    const matchingSkills: string[] = [];
    const missingSkills: string[] = [];

    for (const js of jobSkills) {
      const weight = js.weight ?? (js.isRequired ? 2 : 1);
      totalWeight += weight;
      if (candidateSkillSet.has(js.name.toLowerCase().trim())) {
        matchedWeight += weight;
        matchingSkills.push(js.name);
      } else {
        missingSkills.push(js.name);
      }
    }

    const skillScore = totalWeight > 0 ? Math.round((matchedWeight / totalWeight) * 100) : 70;

    // 2. Experience compatibility (20% weight)
    let experienceScore = 100;
    if (job.experienceMin > 0) {
      if (candidate.experienceYears >= job.experienceMin) {
        experienceScore = 100;
      } else {
        const ratio = Math.max(0, candidate.experienceYears) / job.experienceMin;
        experienceScore = Math.round(Math.max(25, ratio * 100));
      }
    }

    // 3. Job requirements overlap (10% weight)
    const reqText = `${job.requirements || ''} ${job.title}`.trim();
    const reqKeywords = extractKeywords(reqText, 12);
    const resumeLower = candidate.resumeText.toLowerCase();
    const matchedReqCount = reqKeywords.filter((kw) => resumeLower.includes(kw)).length;
    const requirementScore =
      reqKeywords.length > 0 ? Math.round((matchedReqCount / reqKeywords.length) * 100) : 70;

    // 4. Relevant resume keywords overlap (15% weight)
    const descKeywords = extractKeywords(`${job.title} ${job.description}`, 18);
    const matchedDescCount = descKeywords.filter((kw) => resumeLower.includes(kw)).length;
    const keywordScore =
      descKeywords.length > 0 ? Math.round((matchedDescCount / descKeywords.length) * 100) : 65;

    const overallScore = Math.min(
      100,
      Math.max(
        0,
        Math.round(skillScore * 0.55 + experienceScore * 0.2 + requirementScore * 0.1 + keywordScore * 0.15)
      )
    );

    const suggestions: string[] = [];
    if (missingSkills.length > 0) {
      suggestions.push(
        `Highlight experience or projects involving: ${missingSkills.slice(0, 4).join(', ')}.`
      );
    }
    if (candidate.experienceYears < job.experienceMin) {
      suggestions.push(
        `Emphasize leadership, internships, or end-to-end project impact to bridge the ${
          job.experienceMin - candidate.experienceYears
        }-year experience gap.`
      );
    }
    if (keywordScore < 60) {
      suggestions.push('Tailor your resume summary with domain-specific terms from the job description.');
    }
    if (suggestions.length === 0) {
      suggestions.push('Your profile strongly aligns with this role. Consider adding quantified metrics in your cover letter.');
    }

    const explanation = `Scored using deterministic local matching (${this.name}): 55% weighted skill compatibility, 20% experience alignment, 10% requirements coverage, and 15% keyword relevance.`;

    return {
      overallScore,
      skillScore,
      experienceScore,
      requirementScore,
      keywordScore,
      matchingSkills,
      missingSkills,
      suggestions,
      provider: this.name,
      isFallback: true,
      explanation,
    };
  }
}

export function getAIProvider(): AIProvider {
  // Configurable provider interface: defaults to deterministic local matching fallback.
  // When AI_PROVIDER="openai" and AI_API_KEY is supplied, an external provider can be plugged in here.
  if (env.aiProvider === 'openai' && env.aiApiKey) {
    // Gracefully fall back if external SDK is not configured in this build
    return new LocalDeterministicAIProvider();
  }
  return new LocalDeterministicAIProvider();
}

export async function calculateJobMatch(
  candidate: MatchCandidateInput,
  job: MatchJobInput
): Promise<MatchResult> {
  const provider = getAIProvider();
  return provider.matchResumeToJob(candidate, job);
}
