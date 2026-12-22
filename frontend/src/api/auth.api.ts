import { apiClient } from './client';
import { User } from '../types';

export const authApi = {
  registerCandidate: (data: {
    fullName: string;
    email: string;
    password: string;
    location?: string;
    headline?: string;
  }) => apiClient.post<{ success: true; data: { token: string; user: User } }>('/auth/register/candidate', data),

  registerRecruiter: (data: {
    fullName: string;
    email: string;
    password: string;
    companyName: string;
    industry?: string;
    companyLocation?: string;
    title?: string;
  }) => apiClient.post<{ success: true; data: { token: string; user: User } }>('/auth/register/recruiter', data),

  login: (data: { email: string; password: string }) =>
    apiClient.post<{ success: true; data: { token: string; user: User } }>('/auth/login', data),

  me: () => apiClient.get<{ success: true; data: { user: User } }>('/auth/me'),

  logout: () => apiClient.post('/auth/logout'),

  changePassword: (data: { currentPassword: string; newPassword: string }) =>
    apiClient.put('/auth/change-password', data),
};
