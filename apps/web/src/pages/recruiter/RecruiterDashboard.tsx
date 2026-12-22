import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Users, CheckCircle2, CalendarClock, Plus } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';
import { api } from '../../lib/api';
import { Application } from '../../types';
import { formatLabel, statusBadgeClass } from '../../lib/utils';

export function RecruiterDashboard() {
  const [data, setData] = useState<{
    stats: { activeJobs: number; totalJobs: number; totalApplicants: number; shortlisted: number; interviewsScheduled: number };
    jobPerformance: Array<{ title: string; applicants: number; views: number }>;
    recentApplications: Application[];
    company?: { name: string } | null;
  } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/analytics/recruiter')
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="card h-80 animate-pulse bg-slate-100" />;
  }

  const stats = data?.stats || { activeJobs: 0, totalJobs: 0, totalApplicants: 0, shortlisted: 0, interviewsScheduled: 0 };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Recruiter Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">
            {data?.company?.name ? `${data.company.name} · ` : ''}Manage postings, review candidates, and track hiring metrics.
          </p>
        </div>
        <Link to="/recruiter/jobs" className="btn-primary">
          <Plus className="h-4 w-4" /> Post New Job
        </Link>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Active Jobs', value: stats.activeJobs, icon: Briefcase, color: 'text-indigo-600 bg-indigo-50' },
          { label: 'Total Applicants', value: stats.totalApplicants, icon: Users, color: 'text-sky-600 bg-sky-50' },
          { label: 'Shortlisted', value: stats.shortlisted, icon: CheckCircle2, color: 'text-emerald-600 bg-emerald-50' },
          { label: 'Interviews Scheduled', value: stats.interviewsScheduled, icon: CalendarClock, color: 'text-amber-600 bg-amber-50' },
        ].map((c) => {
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

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-6">
          <h2 className="text-base font-bold text-slate-900 mb-4">Job Performance (Applicants)</h2>
          {data?.jobPerformance && data.jobPerformance.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.jobPerformance}>
                  <XAxis dataKey="title" tick={{ fontSize: 10 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="applicants" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-sm text-slate-500 py-12 text-center">Post your first job to see analytics.</p>
          )}
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Recent Applications</h2>
            <Link to="/recruiter/applicants" className="text-xs font-semibold text-indigo-600 hover:underline">
              Review all
            </Link>
          </div>
          {data?.recentApplications && data.recentApplications.length > 0 ? (
            <div className="space-y-3">
              {data.recentApplications.map((app) => (
                <div key={app.id} className="flex items-center justify-between gap-3 border-b border-slate-100 pb-3 last:border-0 last:pb-0">
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-slate-900 truncate">{app.candidate?.fullName}</p>
                    <p className="text-xs text-slate-500 truncate">{app.job?.title}</p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    {typeof app.matchScore === 'number' && (
                      <span className="text-xs font-bold text-indigo-600">{app.matchScore}%</span>
                    )}
                    <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ring-1 ring-inset ${statusBadgeClass(app.status)}`}>
                      {formatLabel(app.status)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500 py-12 text-center">No applications received yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}
