export type UserRole = 'CANDIDATE' | 'RECRUITER' | 'ADMIN';

export interface CandidateProfile {
  id: string;
  headline?: string | null;
  bio?: string | null;
  location?: string | null;
  yearsExperience: number;
  currentTitle?: string | null;
  expectedSalary?: number | null;
  linkedinUrl?: string | null;
  githubUrl?: string | null;
  portfolioUrl?: string | null;
  education?: string | null;
  skillsText?: string | null;
  openToWork: boolean;
}

export interface Company {
  id: string;
  name: string;
  slug: string;
  description?: string | null;
  industry?: string | null;
  size?: string | null;
  location?: string | null;
  website?: string | null;
  logoUrl?: string | null;
  foundedYear?: number | null;
  _count?: { jobs: number };
}

export interface RecruiterProfile {
  id: string;
  companyId?: string | null;
  designation?: string | null;
  department?: string | null;
  bio?: string | null;
  linkedinUrl?: string | null;
  isVerified: boolean;
  company?: Company | null;
}

export interface User {
  id: string;
  email: string;
  fullName: string;
  role: UserRole;
  isActive: boolean;
  isSuspended: boolean;
  phone?: string | null;
  avatarUrl?: string | null;
  createdAt: string;
  candidateProfile?: CandidateProfile | null;
  recruiterProfile?: RecruiterProfile | null;
  _count?: { applications: number; resumes: number };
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

export interface Job {
  id: string;
  companyId: string;
  recruiterId: string;
  title: string;
  description: string;
  responsibilities?: string | null;
  requirements?: string | null;
  location: string;
  salaryMin?: number | null;
  salaryMax?: number | null;
  currency: string;
  experienceMin: number;
  experienceMax?: number | null;
  employmentType: string;
  status: string;
  isRemote: boolean;
  applicationDeadline?: string | null;
  viewsCount: number;
  createdAt: string;
  company: Company;
  skills: string[];
  isSaved?: boolean;
  hasApplied?: boolean;
  matchScore?: number | null;
  match?: MatchResult | null;
  _count?: { applications: number };
}

export interface Resume {
  id: string;
  title: string;
  fileName: string;
  mimeType: string;
  fileSize: number;
  extractedText: string;
  experienceYears?: number | null;
  summary?: string | null;
  isPrimary: boolean;
  createdAt: string;
  skills: Array<{ name: string; confidence: number }>;
}

export interface Interview {
  id: string;
  applicationId: string;
  scheduledAt: string;
  durationMinutes: number;
  type: 'ONLINE' | 'IN_PERSON' | 'PHONE';
  meetingLink?: string | null;
  location?: string | null;
  status: 'SCHEDULED' | 'COMPLETED' | 'CANCELLED' | 'RESCHEDULED';
  feedback?: string | null;
  interviewerName?: string | null;
  application?: Application;
}

export interface Application {
  id: string;
  jobId: string;
  candidateId: string;
  resumeId?: string | null;
  coverLetter?: string | null;
  status: string;
  matchScore?: number | null;
  matchBreakdown?: string | null;
  recruiterNotes?: string | null;
  createdAt: string;
  job: Job;
  candidate?: {
    id: string;
    fullName: string;
    email: string;
    phone?: string | null;
    candidateProfile?: CandidateProfile | null;
  };
  resume?: {
    id: string;
    title: string;
    fileName: string;
    summary?: string | null;
    resumeSkills?: Array<{ skill: { name: string } }>;
  } | null;
  interviews?: Interview[];
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  link?: string | null;
  isRead: boolean;
  createdAt: string;
}
