import { apiClient } from './client';
import { Resume } from '../types';

export const resumeApi = {
  upload: (file: File) => {
    const formData = new FormData();
    formData.append('resume', file);
    return apiClient.post<{ success: true; data: { resume: Resume } }>('/resumes/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  listMine: () => apiClient.get<{ success: true; data: { resumes: Resume[] } }>('/resumes/mine'),
  setPrimary: (id: string) => apiClient.patch<{ success: true; data: { resume: Resume } }>(`/resumes/${id}/primary`),
  remove: (id: string) => apiClient.delete(`/resumes/${id}`),
};
