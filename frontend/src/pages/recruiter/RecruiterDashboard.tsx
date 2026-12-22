import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Users, CheckCircle2, Calendar, Eye, Plus } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, Card, Skeleton, StatCard } from '../../components/ui';
import { MatchScoreBadge, StatusBadge } from '../../components/shared/StatusBadge';
import { recruiterApi, RecruiterDashboardData } from '../../api/recruiter.api';
import { formatDate, formatLabel } from '../../utils/format';

const COLORS = ['#4f46e5', '#0ea5e9', '#10b981', '#f59e0b', '#f43f5e', '#64748b'];

export const RecruiterDashboard: React.FC = () => {
  const [data, setData] = useState<RecruiterDashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    recruiterApi
      .getDashboard()
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <DashboardLayout title="Recruiter Dashboard">
        <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
          {[1, 2, 3, 4, 5].map((i) => (
            <Skeleton key={i} className="h-28 w-full rounded-2xl" />
          ))}
        </div>
        <Skeleton className="h-72 w-full rounded-2xl" />
      </DashboardLayout>
    );
  }

  const stats = data?.stats;
  const nonZeroStatuses = (data?.statusBreakdown || []).filter((s) => s.count > 0);

  return (
    <DashboardLayout title="Recruiter Dashboard">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-6">
        <p className="text-sm text-slate-600">Track your hiring pipeline, job views, and scheduled interviews.</p>
        <Link to="/recruiter/jobs">
          <Button icon={<Plus className="w-4 h-4" />}>Post New Job</Button>
        </Link>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
        <StatCard
          label="Active Jobs"
          value={stats?.activeJobs ?? 0}
          icon={<Briefcase className="w-5 h-5" />}
          accent="indigo"
        />
        <StatCard
          label="Total Applicants"
          value={stats?.totalApplicants ?? 0}
          icon={<Users className="w-5 h-5" />}
          accent="sky"
        />
        <StatCard
          label="Shortlisted"
          value={stats?.shortlistedCandidates ?? 0}
          icon={<CheckCircle2 className="w-5 h-5" />}
          accent="emerald"
        />
        <StatCard
          label="Interviews"
          value={stats?.scheduledInterviews ?? 0}
          hint={`${stats?.completedInterviews ?? 0} completed`}
          icon={<Calendar className="w-5 h-5" />}
          accent="amber"
        />
        <StatCard
          label="Job Views"
          value={stats?.totalViews ?? 0}
          icon={<Eye className="w-5 h-5" />}
          accent="slate"
        />
      </div>

      <div className="grid lg:grid-cols-3 gap-6 mb-6">
        <Card className="p-6 lg:col-span-2">
          <h2 className="text-base font-bold text-slate-900 mb-4">Job Performance (Applicants & Views)</h2>
          <div className="h-72">
            {data?.jobPerformance.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.jobPerformance} margin={{ top: 10, right: 10, left: -10, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="title" tick={{ fontSize: 11 }} interval={0} angle={-12} textAnchor="end" />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="views" name="Views" fill="#c7d2fe" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="applicants" name="Applicants" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-sm text-slate-400">
                No jobs posted yet.
              </div>
            )}
          </div>
        </Card>

        <Card className="p-6">
          <h2 className="text-base font-bold text-slate-900 mb-4">Pipeline Breakdown</h2>
          <div className="h-64">
            {nonZeroStatuses.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={nonZeroStatuses.map((s) => ({ ...s, name: formatLabel(s.status) }))}
                    dataKey="count"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={45}
                    outerRadius={78}
                    paddingAngle={3}
                  >
                    {nonZeroStatuses.map((entry, idx) => (
                      <Cell key={entry.status} fill={COLORS[idx % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-sm text-slate-400">
                No applicants yet.
              </div>
            )}
          </div>
          <div className="mt-2 flex flex-wrap gap-2 justify-center">
            {nonZeroStatuses.map((s, idx) => (
              <span key={s.status} className="inline-flex items-center gap-1.5 text-[11px] text-slate-600">
                <span className="w-2.5 h-2.5 rounded-full" style={{ background: COLORS[idx % COLORS.length] }} />
                {formatLabel(s.status)} ({s.count})
              </span>
            ))}
          </div>
        </Card>
      </div>

      <Card className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-base font-bold text-slate-900">Recent Applications</h2>
          <Link to="/recruiter/applicants" className="text-xs font-semibold text-indigo-600 hover:underline">
            Manage all applicants →
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-slate-500 uppercase border-b border-slate-200">
                <th className="pb-3 font-semibold">Candidate</th>
                <th className="pb-3 font-semibold">Role</th>
                <th className="pb-3 font-semibold">Match</th>
                <th className="pb-3 font-semibold">Status</th>
                <th className="pb-3 font-semibold">Applied</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data?.recentApplications.map((app) => (
                <tr key={app.id} className="hover:bg-slate-50">
                  <td className="py-3 font-medium text-slate-900">
                    {app.candidate?.user?.fullName}
                    <p className="text-xs font-normal text-slate-500">{app.candidate?.user?.email}</p>
                  </td>
                  <td className="py-3 text-slate-700">{app.job.title}</td>
                  <td className="py-3">
                    {app.matchScore !== null && app.matchScore !== undefined ? (
                      <MatchScoreBadge score={app.matchScore} />
                    ) : (
                      '—'
                    )}
                  </td>
                  <td className="py-3">
                    <StatusBadge status={app.status} />
                  </td>
                  <td className="py-3 text-xs text-slate-500">{formatDate(app.appliedAt)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </DashboardLayout>
  );
};
