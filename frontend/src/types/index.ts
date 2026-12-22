export type UserRole = 'CANDIDATE' | 'RECRUITER' | 'ADMIN';
export type EmploymentType = 'FULL_TIME' | 'PART_TIME' | 'CONTRACT' | 'INTERNSHIP' | 'REMOTE';
export type JobStatus = 'DRAFT' | 'PUBLISHED' | 'CLOSED' | 'FLAGGED';
export type ApplicationStatus =
  | 'APPLIED'
  | 'UNDER_REVIEW'
  | 'SHORTLISTED'
  | 'INTERVIEW_SCHEDULED'
  | 'REJECTED'
  | 'HIRED'
  | 'WITHDRAWN';
export type InterviewStatus = 'SCHEDULED' | 'COMPLETED' | 'CANCELLED' | 'RESCHEDULED';
export type InterviewType = 'ONLINE' | 'OFFLINE';

export interface Skill {
  id: string;
  name: string;
  category: string;
}

export interface Company {
  id: string;
  name: string;
  slug: string;
  industry: string;
  size?: string | null;
  website?: string | null;
  location: string;
  description?: string | null;
  logoUrl?: string | null;
  verified?: boolean;
  _count?: { jobs: number };
}

export interface CandidateProfile {
  id: string;
  userId: string;
  headline?: string | null;
  bio?: string | null;
  phone?: string | null;
  location?: string | null;
  experienceYears: number;
  education?: string | null;
  linkedinUrl?: string | null;
  githubUrl?: string | null;
  portfolioUrl?: string | null;
  expectedSalary?: number | null;
  availability?: string | null;
  preferredType?: EmploymentType | null;
  skillsSummary?: string | null;
  completionPercentage?: number;
  resumes?: Resume[];
  user?: { id: string; fullName: string; email: string; role: UserRole };
}

export interface RecruiterProfile {
  id: string;
  userId: string;
  companyId?: string | null;
  title?: string | null;
  phone?: string | null;
  bio?: string | null;
  linkedinUrl?: string | null;
  company?: Company | null;
  user?: { id: string; fullName: string; email: string; role: UserRole };
}

export interface User {
  id: string;
  email: string;
  fullName: string;
  role: UserRole;
  isActive: boolean;
  isSuspended: boolean;
  createdAt?: string;
  candidateProfile?: CandidateProfile | null;
  recruiterProfile?: RecruiterProfile | null;
}

export interface ResumeSkill {
  id: string;
  confidence: number;
  skill: Skill;
}

export interface Resume {
  id: string;
  candidateId: string;
  originalName: string;
  storedName: string;
  mimeType: string;
  fileSize: number;
  extractedText: string;
  isPrimary: boolean;
  uploadedAt: string;
  skills: ResumeSkill[];
}

export interface JobSkill {
  id: string;
  isRequired: boolean;
  skill: Skill;
}

export interface Job {
  id: string;
  recruiterId: string;
  companyId: string;
  title: string;
  description: string;
  requirements?: string | null;
  responsibilities?: string | null;
  location: string;
  salaryMin?: number | null;
  salaryMax?: number | null;
  currency: string;
  experienceMin: number;
  experienceMax?: number | null;
  employmentType: EmploymentType;
  status: JobStatus;
  applicationDeadline?: string | null;
  viewsCount: number;
  createdAt: string;
  updatedAt: string;
  company: Company;
  skills: JobSkill[];
  recruiter?: { id: string; title?: string | null; user: { fullName: string } };
  _count?: { applications: number; views?: number; savedJobs?: number };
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

export interface Interview {
  id: string;
  applicationId: string;
  scheduledAt: string;
  durationMins: number;
  type: InterviewType;
  meetingLink?: string | null;
  location?: string | null;
  status: InterviewStatus;
  interviewer?: string | null;
  feedback?: string | null;
  rating?: number | null;
  application?: {
    job: { id: string; title: string; company?: Company };
    candidate?: { user: { fullName: string; email: string } };
  };
}

export interface Application {
  id: string;
  jobId: string;
  candidateId: string;
  resumeId?: string | null;
  coverLetter?: string | null;
  status: ApplicationStatus;
  matchScore?: number | null;
  matchingDetails?: string | null;
  recruiterNotes?: string | null;
  appliedAt: string;
  updatedAt: string;
  job: Job;
  candidate?: CandidateProfile;
  resume?: { id: string; originalName: string; extractedText?: string; skills?: ResumeSkill[] } | null;
  interviews?: Interview[];
}

export interface SavedJob {
  id: string;
  jobId: string;
  createdAt: string;
  job: Job;
}

export interface Notification {
  id: string;
  userId: string;
  type: string;
  title: string;
  message: string;
  link?: string | null;
  isRead: boolean;
  createdAt: string;
}

export interface PaginationMeta {
  page: number;
  limit: number;
  total: number;
  totalPages: number;
}
