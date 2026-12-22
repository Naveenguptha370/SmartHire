export interface CandidateMatchInput {
  resumeText: string;
  candidateSkills: string[];
  experienceYears: number;
  headline?: string | null;
}

export interface JobMatchInput {
  title: string;
  description: string;
  requirements?: string | null;
  requiredSkills: string[];
  experienceMin: number;
  experienceMax?: number | null;
}

export interface MatchResult {
  provider: 'local' | 'openai' | 'gemini';
  providerNote: string;
  overallScore: number;
  skillScore: number;
  experienceScore: number;
  keywordScore: number;
  matchingSkills: string[];
  missingSkills: string[];
  suggestions: string[];
}

export interface MatchingProvider {
  readonly name: 'local' | 'openai' | 'gemini';
  computeMatch(candidate: CandidateMatchInput, job: JobMatchInput): Promise<MatchResult>;
}
