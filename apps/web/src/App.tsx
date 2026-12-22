import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ToastProvider } from './context/ToastContext';
import { PublicLayout } from './components/layout/PublicLayout';
import { DashboardLayout } from './components/layout/DashboardLayout';
import { ProtectedRoute } from './components/shared/ProtectedRoute';

import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { JobsPage } from './pages/JobsPage';
import { JobDetailPage } from './pages/JobDetailPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { SettingsPage } from './pages/SettingsPage';

import { CandidateDashboard } from './pages/candidate/CandidateDashboard';
import { CandidateProfilePage } from './pages/candidate/CandidateProfilePage';
import { ResumeManagementPage } from './pages/candidate/ResumeManagementPage';
import { ApplicationsPage } from './pages/candidate/ApplicationsPage';
import { SavedJobsPage } from './pages/candidate/SavedJobsPage';

import { RecruiterDashboard } from './pages/recruiter/RecruiterDashboard';
import { ManageJobsPage } from './pages/recruiter/ManageJobsPage';
import { ApplicantsPage } from './pages/recruiter/ApplicantsPage';
import { InterviewsPage } from './pages/recruiter/InterviewsPage';

import { AdminDashboard } from './pages/admin/AdminDashboard';
import { UserManagementPage } from './pages/admin/UserManagementPage';

export function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            {/* Public routes */}
            <Route element={<PublicLayout />}>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/jobs" element={<JobsPage />} />
              <Route path="/jobs/:id" element={<JobDetailPage />} />
            </Route>

            {/* Candidate dashboard */}
            <Route
              element={
                <ProtectedRoute roles={['CANDIDATE']}>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/candidate/dashboard" element={<CandidateDashboard />} />
              <Route path="/candidate/profile" element={<CandidateProfilePage />} />
              <Route path="/candidate/resumes" element={<ResumeManagementPage />} />
              <Route path="/candidate/applications" element={<ApplicationsPage />} />
              <Route path="/candidate/saved" element={<SavedJobsPage />} />
            </Route>

            {/* Recruiter dashboard */}
            <Route
              element={
                <ProtectedRoute roles={['RECRUITER']}>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/recruiter/dashboard" element={<RecruiterDashboard />} />
              <Route path="/recruiter/jobs" element={<ManageJobsPage />} />
              <Route path="/recruiter/applicants" element={<ApplicantsPage />} />
              <Route path="/recruiter/interviews" element={<InterviewsPage />} />
            </Route>

            {/* Admin dashboard */}
            <Route
              element={
                <ProtectedRoute roles={['ADMIN']}>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/admin/dashboard" element={<AdminDashboard />} />
              <Route path="/admin/users" element={<UserManagementPage />} />
            </Route>

            {/* Shared authenticated settings */}
            <Route
              element={
                <ProtectedRoute>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/settings" element={<SettingsPage />} />
            </Route>

            {/* 404 */}
            <Route element={<PublicLayout />}>
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}

export default App;
