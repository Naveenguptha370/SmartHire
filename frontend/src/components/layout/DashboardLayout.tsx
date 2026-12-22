import React, { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import {
  Sparkles,
  LayoutDashboard,
  User,
  FileText,
  Briefcase,
  Bookmark,
  Users,
  Calendar,
  Shield,
  Settings,
  LogOut,
  Search,
  Menu,
  X,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { NotificationBell } from './NotificationBell';
import { Badge } from '../ui';

interface NavItem {
  label: string;
  to: string;
  icon: React.ReactNode;
}

export const DashboardLayout: React.FC<{ children: React.ReactNode; title?: string }> = ({
  children,
  title,
}) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navItems: NavItem[] =
    user?.role === 'RECRUITER'
      ? [
          { label: 'Overview', to: '/recruiter/dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
          { label: 'Manage Jobs', to: '/recruiter/jobs', icon: <Briefcase className="w-4 h-4" /> },
          { label: 'Applicants', to: '/recruiter/applicants', icon: <Users className="w-4 h-4" /> },
          { label: 'Interviews', to: '/recruiter/interviews', icon: <Calendar className="w-4 h-4" /> },
          { label: 'Settings', to: '/settings', icon: <Settings className="w-4 h-4" /> },
        ]
      : user?.role === 'ADMIN'
      ? [
          { label: 'Analytics', to: '/admin/dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
          { label: 'User Management', to: '/admin/users', icon: <Shield className="w-4 h-4" /> },
          { label: 'Browse Jobs', to: '/jobs', icon: <Search className="w-4 h-4" /> },
          { label: 'Settings', to: '/settings', icon: <Settings className="w-4 h-4" /> },
        ]
      : [
          { label: 'Overview', to: '/candidate/dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
          { label: 'Find Jobs', to: '/jobs', icon: <Search className="w-4 h-4" /> },
          { label: 'My Profile', to: '/candidate/profile', icon: <User className="w-4 h-4" /> },
          { label: 'Resumes', to: '/candidate/resumes', icon: <FileText className="w-4 h-4" /> },
          { label: 'Applications', to: '/candidate/applications', icon: <Briefcase className="w-4 h-4" /> },
          { label: 'Saved Jobs', to: '/candidate/saved-jobs', icon: <Bookmark className="w-4 h-4" /> },
          { label: 'Settings', to: '/settings', icon: <Settings className="w-4 h-4" /> },
        ];

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const sidebarContent = (
    <div className="flex flex-col h-full">
      <div className="h-16 px-5 flex items-center justify-between border-b border-slate-100">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-600 to-slate-900 text-white flex items-center justify-center">
            <Sparkles className="w-4 h-4" />
          </div>
          <span className="text-base font-extrabold tracking-tight text-slate-900">
            Smart<span className="text-indigo-600">Hire</span>
          </span>
        </Link>
        <button className="lg:hidden p-1 text-slate-500" onClick={() => setSidebarOpen(false)}>
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="px-4 py-3">
        <Badge variant="indigo" className="w-full justify-center py-1">
          {user?.role} PORTAL
        </Badge>
      </div>

      <nav className="flex-1 px-3 space-y-1 overflow-y-auto">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            onClick={() => setSidebarOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
              }`
            }
          >
            {item.icon}
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-slate-100">
        <div className="flex items-center gap-3 mb-3 px-1">
          <div className="w-9 h-9 rounded-full bg-slate-900 text-white text-xs font-bold flex items-center justify-center shrink-0">
            {user?.fullName?.slice(0, 2).toUpperCase() || 'U'}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-semibold text-slate-900 truncate">{user?.fullName}</p>
            <p className="text-xs text-slate-500 truncate">{user?.email}</p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-sm font-medium text-rose-600 hover:bg-rose-50 transition-colors"
        >
          <LogOut className="w-4 h-4" />
          Sign Out
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Desktop sidebar */}
      <aside className="hidden lg:flex w-64 flex-col bg-white border-r border-slate-200 shrink-0 sticky top-0 h-screen">
        {sidebarContent}
      </aside>

      {/* Mobile sidebar drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-slate-900/50" onClick={() => setSidebarOpen(false)} />
          <aside className="relative w-64 bg-white h-full shadow-xl">{sidebarContent}</aside>
        </div>
      )}

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 h-16 bg-white/90 backdrop-blur border-b border-slate-200 px-4 sm:px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button
              className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
            >
              <Menu className="w-5 h-5" />
            </button>
            <h1 className="text-lg font-bold text-slate-900 truncate">{title || 'Dashboard'}</h1>
          </div>
          <div className="flex items-center gap-3">
            <NotificationBell />
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};
