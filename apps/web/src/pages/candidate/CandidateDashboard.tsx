import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Briefcase,
  Clock,
  CheckCircle2,
  XCircle,
  Bookmark,
  Sparkles,
  FileText,
  ArrowRight,
} from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';
import { api } from '../../lib/api';
import { Application, Job, Notification } from '../../types';
import { formatLabel, matchScoreColor, statusBadgeClass, timeAgo } from '../../lib/utils';

interface CandidateStats {
  totalApplications: number;
  pendingApplications: number;
  shortlistedApplications: number;
  rejectedApplications: number;
  savedJobs: number;
  resumesUploaded: number;
  profileCompletion: number;
}

export function CandidateDashboard() {
  const [stats, setStats] = useState<CandidateStats | null>(null);
  const [statusData, setStatusData] = useState<Array<{ status: string; count: number }>>([]);
  const [recentApps, setRecentApps] = useState<Application[]>([]);
  const [recentActivity, setRecentActivity] = useState<Notification[]>([]);
  const [recommendations, setRecommendations] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [dashRes, recRes] = await Promise.all([
          api.get('/analytics/candidate'),
          api.get('/jobs/recommendations/me'),
        ]);
        setStats(dashRes.data.data.stats);
        setStatusData(
          (dashRes.data.data.statusBreakdown || []).map((d: { status: string; count: number }) => ({
            status: formatLabel(d.status),
            count: d.count,
          }))
        );
        setRecentApps(dashRes.data.data.recentApplications || []);
        setRecentActivity(dashRes.data.data.recentActivity || []);
        setRecommendations(recRes.data.data || []);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="card h-28 bg-slate-100" />
          ))}
        </div>
        <div className="card h-64 bg-slate-100" />
      </div>
    );
  }

  const statCards = [
    { label: 'Total Applications', value: stats?.totalApplications ?? 0, icon: Briefcase, color: 'text-indigo-600 bg-indigo-50' },
    { label: 'Pending', value: stats?.pendingApplications ?? 0, icon: Clock, color: 'text-amber-600 bg-amber-50' },
    { label: 'Shortlisted / Interview', value: stats?.shortlistedApplications ?? 0, icon: CheckCircle2, color: 'text-emerald-600 bg-emerald-50' },
    { label: 'Rejected', value: stats?.rejectedApplications ?? 0, icon: XCircle, color: 'text-rose-600 bg-rose-50' },
    { label: 'Saved Jobs', value: stats?.savedJobs ?? 0, icon: Bookmark, color: 'text-sky-600 bg-sky-50' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Candidate Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Track your job search, match scores, and upcoming interviews.</p>
        </div>
        <Link to="/jobs" className="btn-primary">
          Browse Jobs <ArrowRight className="h-4 w-4" />
        </Link>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        {statCards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="card p-5">
              <div className={`flex h-9 w-9 items-center justify-center rounded-lg ${c.color} mb-3`}>
                <Icon className="h-4 w-4" />
              </div>
              <p className="text-2xl font-bold text-slate-900">{c.value}</p>
              <p className="text-xs font-medium text-slate-500 mt-0.5">{c.label}</p>
            </div>
          );
        })}
      </div>

      {/* Profile completion + Chart */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900">Profile Completion</h2>
            <span className="text-sm font-bold text-indigo-600">{stats?.profileCompletion ?? 0}%</span>
          </div>
          <div className="h-2.5 w-full rounded-full bg-slate-100 overflow-hidden">
            <div
              className="h-full rounded-full bg-indigo-600 transition-all"
              style={{ width: `${stats?.profileCompletion ?? 0}%` }}
            />
          </div>
          <p className="text-xs text-slate-500">
            Complete your skills and upload a primary resume to improve AI matching accuracy.
          </p>
          <div className="flex flex-col gap-2 pt-2">
            <Link to="/candidate/profile" className="btn-secondary w-full !py-2">
              Update Profile
            </Link>
            <Link to="/candidate/resumes" className="btn-primary w-full !py-2">
              <FileText className="h-4 w-4" />
              Manage Resumes ({stats?.resumesUploaded ?? 0})
            </Link>
          </div>
        </div>

        <div className="card p-6 lg:col-span-2">
          <h2 className="text-base font-bold text-slate-900 mb-4">Application Pipeline</h2>
          {statusData.length > 0 ? (
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={statusData}>
                  <XAxis dataKey="status" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-56 flex items-center justify-center text-sm text-slate-500">
              Apply to jobs to see your pipeline chart here.
            </div>
          )}
        </div>
      </div>

      {/* Recommendations */}
      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-indigo-600" />
            Recommended Jobs for You
          </h2>
          <Link to="/jobs" className="text-xs font-semibold text-indigo-600 hover:underline">
            View all
          </Link>
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {recommendations.slice(0, 3).map((job) => (
            <Link
              key={job.id}
              to={`/jobs/${job.id}`}
              className="rounded-xl border border-slate-200 p-4 hover:border-indigo-300 hover:shadow-sm transition"
            >
              <div className="flex items-start justify-between gap-2">
                <p className="font-semibold text-slate-900 text-sm line-clamp-1">{job.title}</p>
                {typeof job.matchScore === 'number' && (
                  <span className={`shrink-0 rounded-full border px-2 py-0.5 text-[11px] font-bold ${matchScoreColor(job.matchScore)}`}>
                    {job.matchScore}%
                  </span>
                )}
              </div>
              <p className="text-xs text-indigo-600 font-medium mt-1">{job.company?.name}</p>
              <p className="text-xs text-slate-500 mt-1">{job.location}</p>
            </Link>
          ))}
        </div>
      </div>

      {/* Recent Applications & Activity */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Recent Applications</h2>
            <Link to="/candidate/applications" className="text-xs font-semibold text-indigo-600 hover:underline">
              See all
            </Link>
          </div>
          {recentApps.length === 0 ? (
            <p className="text-sm text-slate-500">You haven't applied to any jobs yet.</p>
          ) : (
            <div className="space-y-3">
              {recentApps.map((app) => (
                <div key={app.id} className="flex items-center justify-between gap-3 border-b border-slate-100 pb-3 last:border-0 last:pb-0">
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-slate-900 truncate">{app.job.title}</p>
                    <p className="text-xs text-slate-500">{app.job.company?.name}</p>
                  </div>
                  <span className={`shrink-0 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ring-1 ring-inset ${statusBadgeClass(app.status)}`}>
                    {formatLabel(app.status)}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card p-6">
          <h2 className="text-base font-bold text-slate-900 mb-4">Recent Activity</h2>
          {recentActivity.length === 0 ? (
            <p className="text-sm text-slate-500">No recent notifications.</p>
          ) : (
            <div className="space-y-3">
              {recentActivity.map((n) => (
                <div key={n.id} className="border-b border-slate-100 pb-3 last:border-0 last:pb-0">
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm font-semibold text-slate-900">{n.title}</p>
                    <span className="text-[11px] text-slate-400">{timeAgo(n.createdAt)}</span>
                  </div>
                  <p className="text-xs text-slate-600 mt-0.5">{n.message}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
