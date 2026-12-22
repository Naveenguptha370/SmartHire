import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Sparkles, LogOut, LayoutDashboard } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { Button } from '../ui';

export const PublicLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const dashboardHref =
    user?.role === 'ADMIN'
      ? '/admin/dashboard'
      : user?.role === 'RECRUITER'
      ? '/recruiter/dashboard'
      : '/candidate/dashboard';

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="sticky top-0 z-30 bg-white/90 backdrop-blur border-b border-slate-200/80">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-600 to-slate-900 flex items-center justify-center text-white shadow-sm">
              <Sparkles className="w-5 h-5" />
            </div>
            <span className="text-lg font-extrabold tracking-tight text-slate-900">
              Smart<span className="text-indigo-600">Hire</span>
            </span>
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600">
            <Link to="/jobs" className="hover:text-indigo-600 transition-colors">
              Browse Jobs
            </Link>
            <Link to="/#features" className="hover:text-indigo-600 transition-colors">
              AI Matching
            </Link>
            <Link to="/#how-it-works" className="hover:text-indigo-600 transition-colors">
              How It Works
            </Link>
          </nav>

          <div className="flex items-center gap-2.5">
            {user ? (
              <>
                <Link to={dashboardHref}>
                  <Button size="sm" variant="primary" icon={<LayoutDashboard className="w-4 h-4" />}>
                    Dashboard
                  </Button>
                </Link>
                <Button
                  size="sm"
                  variant="ghost"
                  icon={<LogOut className="w-4 h-4" />}
                  onClick={async () => {
                    await logout();
                    navigate('/');
                  }}
                >
                  <span className="hidden sm:inline">Logout</span>
                </Button>
              </>
            ) : (
              <>
                <Link to="/login">
                  <Button size="sm" variant="ghost">
                    Sign In
                  </Button>
                </Link>
                <Link to="/register">
                  <Button size="sm" variant="primary">
                    Get Started
                  </Button>
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1">{children}</main>

      <footer className="bg-slate-900 text-slate-400 border-t border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm">
          <div className="flex items-center gap-2 text-white font-semibold">
            <Sparkles className="w-4 h-4 text-indigo-400" />
            SmartHire — AI-Powered Job Portal
          </div>
          <p className="text-slate-500">© {new Date().getFullYear()} SmartHire. Built with React, TypeScript, Express & Prisma SQLite.</p>
        </div>
      </footer>
    </div>
  );
};
