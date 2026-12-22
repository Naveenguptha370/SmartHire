import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Users, Briefcase, FileCheck, Building2, ShieldAlert } from 'lucide-react';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, BarChart, Bar, XAxis, YAxis } from 'recharts';
import { api } from '../../lib/api';
import { formatLabel, timeAgo } from '../../lib/utils';

const COLORS = ['#4f46e5', '#0ea5e9', '#10b981', '#f59e0b'];

export function AdminDashboard() {
  const [data, setData] = useState<{
    stats: {
      totalUsers: number;
      totalCandidates: number;
      totalRecruiters: number;
      totalJobs: number;
      activeJobs: number;
      totalApplications: number;
      totalCompanies: number;
    };
    jobsByType: Array<{ type: string; count: number }>;
    roleDistribution: Array<{ role: string; count: number }>;
    recentAuditLogs: Array<{ id: string; action: string; entityType: string; details?: string; createdAt: string; user?: { fullName: string } | null }>;
  } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/analytics/admin')
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading || !data) {
    return <div className="card h-96 animate-pulse bg-slate-100" />;
  }

  const s = data.stats;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Admin Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Platform-wide metrics, user distribution, and audit trail.</p>
        </div>
        <Link to="/admin/users" className="btn-primary">
          <Users className="h-4 w-4" /> Manage Users
        </Link>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Total Users', value: s.totalUsers, icon: Users, color: 'text-indigo-600 bg-indigo-50' },
          { label: 'Active / Total Jobs', value: `${s.activeJobs} / ${s.totalJobs}`, icon: Briefcase, color: 'text-emerald-600 bg-emerald-50' },
          { label: 'Total Applications', value: s.totalApplications, icon: FileCheck, color: 'text-sky-600 bg-sky-50' },
          { label: 'Companies', value: s.totalCompanies, icon: Building2, color: 'text-amber-600 bg-amber-50' },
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
          <h2 className="text-base font-bold text-slate-900 mb-4">Users by Role</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data.roleDistribution} dataKey="count" nameKey="role" cx="50%" cy="50%" outerRadius={85} label>
                  {data.roleDistribution.map((_entry, index) => (
                    <Cell key={index} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-6">
          <h2 className="text-base font-bold text-slate-900 mb-4">Jobs by Employment Type</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.jobsByType.map((j) => ({ type: formatLabel(j.type), count: j.count }))}>
                <XAxis dataKey="type" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#4f46e5" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card p-6">
        <h2 className="text-base font-bold text-slate-900 mb-4 flex items-center gap-2">
          <ShieldAlert className="h-4 w-4 text-indigo-600" />
          Recent Audit Logs
        </h2>
        <div className="divide-y divide-slate-100">
          {data.recentAuditLogs.map((log) => (
            <div key={log.id} className="py-3 flex flex-wrap items-center justify-between gap-2 text-sm">
              <div>
                <span className="font-semibold text-slate-900">{log.action}</span>
                <span className="text-slate-400 mx-2">·</span>
                <span className="text-xs text-slate-600">{log.user?.fullName || 'System'}</span>
                {log.details && <p className="text-xs text-slate-500 mt-0.5">{log.details}</p>}
              </div>
              <span className="text-xs text-slate-400">{timeAgo(log.createdAt)}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
