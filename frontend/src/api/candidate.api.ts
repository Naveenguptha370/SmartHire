import { apiClient } from './client';
import { Application, CandidateProfile } from '../types';

export interface CandidateDashboardData {
  stats: {
    totalApplications: number;
    pendingApplications: number;
    shortlistedApplications: number;
    rejectedApplications: number;
    savedJobs: number;
    unreadNotifications: number;
    resumesCount: number;
    profileCompletion: number;
  };
  recentApplications: Application[];
}

export const candidateApi = {
  getProfile: () => apiClient.get<{ success: true; data: { profile: CandidateProfile } }>('/candidates/profile'),
  updateProfile: (data: Partial<CandidateProfile> & { fullName?: string }) =>
    apiClient.put<{ success: true; data: { profile: CandidateProfile } }>('/candidates/profile', data),
  getDashboard: () => apiClient.get<{ success: true; data: CandidateDashboardData }>('/candidates/dashboard'),
};
