import { apiClient } from './client';
import { Application, Interview, Job, MatchResult, Notification, SavedJob, User } from '../types';

export const applicationApi = {
  apply: (data: { jobId: string; resumeId?: string; coverLetter?: string }) =>
    apiClient.post<{ success: true; data: { application: Application; match: MatchResult } }>('/applications', data),
  listMine: () => apiClient.get<{ success: true; data: { applications: Application[] } }>('/applications/mine'),
  withdraw: (id: string) => apiClient.patch(`/applications/${id}/withdraw`),
  listForRecruiter: (jobId?: string) =>
    apiClient.get<{ success: true; data: { applications: Application[] } }>('/applications/recruiter', {
      params: jobId ? { jobId } : undefined,
    }),
  updateStatus: (id: string, data: { status: string; recruiterNotes?: string }) =>
    apiClient.patch<{ success: true; data: { application: Application } }>(`/applications/${id}/status`, data),
};

export const interviewApi = {
  list: () => apiClient.get<{ success: true; data: { interviews: Interview[] } }>('/interviews'),
  schedule: (data: {
    applicationId: string;
    scheduledAt: string;
    durationMins?: number;
    type: 'ONLINE' | 'OFFLINE';
    meetingLink?: string;
    location?: string;
    interviewer?: string;
  }) => apiClient.post<{ success: true; data: { interview: Interview } }>('/interviews', data),
  update: (id: string, data: Record<string, unknown>) =>
    apiClient.put<{ success: true; data: { interview: Interview } }>(`/interviews/${id}`, data),
};

export const notificationApi = {
  list: () =>
    apiClient.get<{ success: true; data: { notifications: Notification[]; unreadCount: number } }>('/notifications'),
  markRead: (id: string) => apiClient.patch(`/notifications/${id}/read`),
  markAllRead: () => apiClient.patch('/notifications/read-all'),
};

export const savedJobApi = {
  list: () => apiClient.get<{ success: true; data: { savedJobs: SavedJob[] } }>('/saved-jobs'),
  save: (jobId: string) => apiClient.post(`/saved-jobs/${jobId}`),
  remove: (jobId: string) => apiClient.delete(`/saved-jobs/${jobId}`),
};

export const matchingApi = {
  matchJob: (jobId: string, resumeId?: string) =>
    apiClient.get<{ success: true; data: { match: MatchResult } }>(`/matching/job/${jobId}`, {
      params: resumeId ? { resumeId } : undefined,
    }),
  recommendations: (limit = 6) =>
    apiClient.get<{ success: true; data: { recommendations: { job: Job; match: MatchResult }[] } }>(
      '/matching/recommendations',
      { params: { limit } }
    ),
  analyzeJob: (data: { title?: string; description: string }) =>
    apiClient.post<{
      success: true;
      data: { analysis: { provider: string; extractedSkills: { name: string; category: string }[]; skillCount: number } };
    }>('/matching/analyze-job', data),
};

export interface AdminAnalyticsData {
  stats: {
    totalUsers: number;
    totalCandidates: number;
    totalRecruiters: number;
    totalCompanies: number;
    totalJobs: number;
    activeJobs: number;
    flaggedJobs: number;
    totalApplications: number;
    totalInterviews: number;
  };
  jobsByType: { type: string; count: number }[];
  applicationsByStatus: { status: string; count: number }[];
  recentAuditLogs: {
    id: string;
    action: string;
    entityType: string;
    details?: string | null;
    createdAt: string;
    user?: { fullName: string; email: string; role: string } | null;
  }[];
}

export const adminApi = {
  getAnalytics: () => apiClient.get<{ success: true; data: AdminAnalyticsData }>('/admin/analytics'),
  listUsers: (params?: { role?: string; search?: string }) =>
    apiClient.get<{ success: true; data: { users: User[] } }>('/admin/users', { params }),
  updateUser: (id: string, data: { isActive?: boolean; isSuspended?: boolean; role?: string }) =>
    apiClient.patch<{ success: true; data: { user: User } }>(`/admin/users/${id}`, data),
  listJobs: () => apiClient.get<{ success: true; data: { jobs: Job[] } }>('/admin/jobs'),
  moderateJob: (id: string, data: { status: string; reason?: string }) =>
    apiClient.patch(`/admin/jobs/${id}/moderate`, data),
  listApplications: () => apiClient.get<{ success: true; data: { applications: Application[] } }>('/admin/applications'),
  listAuditLogs: (params?: { entityType?: string; limit?: number }) =>
    apiClient.get<{
      success: true;
      data: { auditLogs: AdminAnalyticsData['recentAuditLogs'] };
    }>('/admin/audit-logs', { params }),
};
