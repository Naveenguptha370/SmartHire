export type UserRole = 'CANDIDATE' | 'RECRUITER' | 'ADMIN';

export interface JwtPayload {
  userId: string;
  email: string;
  role: UserRole;
  fullName: string;
}

export interface AuthUser {
  id: string;
  email: string;
  fullName: string;
  role: UserRole;
  isActive: boolean;
  isSuspended: boolean;
  candidateProfileId?: string | null;
  recruiterProfileId?: string | null;
  companyId?: string | null;
}
