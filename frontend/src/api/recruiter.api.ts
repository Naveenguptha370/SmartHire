import { apiClient } from './client';
import { Application, Company, RecruiterProfile } from '../types';

export interface RecruiterDashboardData {
  stats: {
    totalJobs: number;
    activeJobs: number;
    totalApplicants: number;
    shortlistedCandidates: number;
    scheduledInterviews: number;
    completedInterviews: number;
    totalViews: number;
  };
  statusBreakdown: { status: string; count: number }[];
  jobPerformance: { id: string; title: string; applicants: number; views: number; status: string }[];
  recentApplications: Application[];
}

export const recruiterApi = {
  getProfile: () => apiClient.get<{ success: true; data: { profile: RecruiterProfile } }>('/recruiters/profile'),
  updateProfile: (data: Partial<RecruiterProfile> & { fullName?: string }) =>
    apiClient.put<{ success: true; data: { profile: RecruiterProfile } }>('/recruiters/profile', data),
  getDashboard: () => apiClient.get<{ success: true; data: RecruiterDashboardData }>('/recruiters/dashboard'),
  updateCompany: (data: Partial<Company>) =>
    apiClient.put<{ success: true; data: { company: Company } }>('/companies/me/profile', data),
};
