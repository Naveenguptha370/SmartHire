import { apiClient } from './client';
import { Job, PaginationMeta } from '../types';

export interface JobQueryParams {
  search?: string;
  location?: string;
  employmentType?: string;
  minSalary?: number;
  maxSalary?: number;
  minExperience?: number;
  maxExperience?: number;
  skills?: string;
  sortBy?: 'newest' | 'relevance' | 'salary_desc';
  page?: number;
  limit?: number;
}

export const jobApi = {
  listPublic: (params: JobQueryParams = {}) =>
    apiClient.get<{ success: true; data: { jobs: Job[] }; meta: PaginationMeta }>('/jobs', { params }),

  getById: (id: string) => apiClient.get<{ success: true; data: { job: Job } }>(`/jobs/${id}`),

  listMine: () => apiClient.get<{ success: true; data: { jobs: Job[] } }>('/jobs/recruiter/mine'),

  create: (data: Record<string, unknown>) =>
    apiClient.post<{ success: true; data: { job: Job } }>('/jobs', data),

  update: (id: string, data: Record<string, unknown>) =>
    apiClient.put<{ success: true; data: { job: Job } }>(`/jobs/${id}`, data),

  remove: (id: string) => apiClient.delete(`/jobs/${id}`),

  listSkills: () =>
    apiClient.get<{ success: true; data: { skills: { id: string; name: string; category: string; _count?: { jobSkills: number } }[] } }>(
      '/jobs/meta/skills'
    ),
};
