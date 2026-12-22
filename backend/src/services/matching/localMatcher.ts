import {
  CandidateMatchInput,
  JobMatchInput,
  MatchResult,
  MatchingProvider,
} from './matching.interface';
import { extractSkillsFromText } from '../../utils/skillCatalog';

const STOP_WORDS = new Set([
  'the', 'and', 'for', 'with', 'that', 'this', 'from', 'have', 'will', 'your',
  'about', 'into', 'over', 'more', 'than', 'also', 'work', 'team', 'using',
  'years', 'year', 'experience', 'role', 'strong', 'skills', 'skill', 'ability',
  'good', 'looking', 'build', 'working', 'required', 'preferred', 'must',
]);

function tokenizeKeywords(text: string): Set<string> {
  const words = text
    .toLowerCase()
    .replace(/[^a-z0-9+#.\s-]/g, ' ')
    .split(/\s+/)
    .map((w) => w.trim())
    .filter((w) => w.length >= 3 && !STOP_WORDS.has(w));
  return new Set(words);
}

export class LocalDeterministicMatcher implements MatchingProvider {
  public readonly name = 'local' as const;

  async computeMatch(candidate: CandidateMatchInput, job: JobMatchInput): Promise<MatchResult> {
    // 1. Gather normalized skill sets
    const candidateSkillSet = new Set(candidate.candidateSkills.map((s) => s.toLowerCase().trim()));
    for (const extracted of extractSkillsFromText(`${candidate.resumeText} ${candidate.headline || ''}`)) {
      candidateSkillSet.add(extracted.name.toLowerCase());
    }

    const jobSkillMap = new Map<string, string>();
    for (const s of job.requiredSkills) {
      jobSkillMap.set(s.toLowerCase().trim(), s);
    }
    if (jobSkillMap.size === 0) {
      for (const extracted of extractSkillsFromText(`${job.title} ${job.description} ${job.requirements || ''}`)) {
        jobSkillMap.set(extracted.name.toLowerCase(), extracted.name);
      }
    }

    const matchingSkills: string[] = [];
    const missingSkills: string[] = [];

    for (const [lower, original] of jobSkillMap.entries()) {
      if (candidateSkillSet.has(lower)) {
        matchingSkills.push(original);
      } else {
        missingSkills.push(original);
      }
    }

    const totalJobSkills = jobSkillMap.size;
    const skillScore =
      totalJobSkills > 0
        ? Math.round((matchingSkills.length / totalJobSkills) * 100)
        : 60;

    // 2. Experience compatibility score
    let experienceScore = 100;
    if (candidate.experienceYears < job.experienceMin) {
      const gap = job.experienceMin - candidate.experienceYears;
      experienceScore = Math.max(25, 100 - gap * 20);
    } else if (job.experienceMax !== null && job.experienceMax !== undefined && candidate.experienceYears > job.experienceMax + 3) {
      experienceScore = 82;
    }

    // 3. Relevant keyword overlap
    const jobKeywords = tokenizeKeywords(`${job.title} ${job.description} ${job.requirements || ''}`);
    const candidateKeywords = tokenizeKeywords(`${candidate.headline || ''} ${candidate.resumeText}`);
    let overlapCount = 0;
    for (const kw of jobKeywords) {
      if (candidateKeywords.has(kw)) {
        overlapCount++;
      }
    }
    const keywordScore =
      jobKeywords.size > 0
        ? Math.min(100, Math.round((overlapCount / Math.min(jobKeywords.size, 30)) * 100))
        : 50;

    // Weighted total: 55% skills, 25% experience, 20% keywords
    const overallScore = Math.min(
      100,
      Math.max(0, Math.round(skillScore * 0.55 + experienceScore * 0.25 + keywordScore * 0.2))
    );

    // 4. Transparent actionable improvement suggestions
    const suggestions: string[] = [];
    if (missingSkills.length > 0) {
      const topMissing = missingSkills.slice(0, 4).join(', ');
      suggestions.push(`Add demonstrated experience with missing skills: ${topMissing}.`);
    } else if (totalJobSkills > 0) {
      suggestions.push('Your resume covers all listed required skills for this position.');
    }

    if (candidate.experienceYears < job.experienceMin) {
      suggestions.push(
        `This role asks for ${job.experienceMin}+ years of experience; highlight high-impact projects, internships, and measurable outcomes.`
      );
    }

    if (keywordScore < 55) {
      suggestions.push(
        `Tailor your summary and project bullets to mirror domain keywords from "${job.title}".`
      );
    }

    if (!candidate.resumeText || candidate.resumeText.trim().length < 100) {
      suggestions.push('Upload a detailed PDF or DOCX resume to improve match accuracy.');
    }

    return {
      provider: 'local',
      providerNote: 'Calculated by SmartHire deterministic local matching engine (no external AI API key required).',
      overallScore,
      skillScore,
      experienceScore,
      keywordScore,
      matchingSkills,
      missingSkills,
      suggestions,
    };
  }
}
