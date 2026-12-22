import React, { useEffect, useState } from 'react';
import { Users, Briefcase, FileCheck2, Building2, ShieldAlert, Calendar } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, Card, Skeleton, StatCard } from '../../components/ui';
import { StatusBadge } from '../../components/shared/StatusBadge';
import { adminApi, AdminAnalyticsData } from '../../api/services.api';
import { Job } from '../../types';
import { useToast } from '../../context/ToastContext';
import { formatDate, formatLabel, getApiErrorMessage } from '../../utils/format';

export const AdminDashboard: React.FC = () => {
  const toast = useToast();
  const [data, setData] = useState<AdminAnalyticsData | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [auditFilter, setAuditFilter] = useState('');
  const [auditLogs, setAuditLogs] = useState<AdminAnalyticsData['recentAuditLogs']>([]);

  const load = async () => {
    setLoading(true);
    try {
      const [aRes, jRes] = await Promise.all([adminApi.getAnalytics(), adminApi.listJobs()]);
      setData(aRes.data.data);
      setAuditLogs(aRes.data.data.recentAuditLogs);
      setJobs(jRes.data.data.jobs);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  useEffect(() => {
    adminApi
      .listAuditLogs({ entityType: auditFilter || undefined, limit: 25 })
      .then((res) => setAuditLogs(res.data.data.auditLogs))
      .catch(() => {});
  }, [auditFilter]);

  const handleModerate = async (jobId: string, status: string) => {
    try {
      await adminApi.moderateJob(jobId, { status });
      toast.success(`Job status updated to ${status}`);
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="Admin Analytics">
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-28 rounded-2xl" />
          ))}
        </div>
        <Skeleton className="h-72 rounded-2xl" />
      </DashboardLayout>
    );
  }

  const s = data?.stats;

  return (
    <DashboardLayout title="Admin Analytics">
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 mb-6">
        <StatCard label="Total Users" value={s?.totalUsers ?? 0} icon={<Users className="w-5 h-5" />} accent="indigo" />
        <StatCard label="Candidates" value={s?.totalCandidates ?? 0} icon={<Users className="w-5 h-5" />} accent="sky" />
        <StatCard label="Recruiters" value={s?.totalRecruiters ?? 0} icon={<Building2 className="w-5 h-5" />} accent="emerald" />
        <StatCard label="Active Jobs" value={s?.activeJobs ?? 0} hint={`${s?.totalJobs ?? 0} total`} icon={<Briefcase className="w-5 h-5" />} accent="indigo" />
        <StatCard label="Applications" value={s?.totalApplications ?? 0} icon={<FileCheck2 className="w-5 h-5" />} accent="amber" />
        <StatCard label="Interviews" value={s?.totalInterviews ?? 0} icon={<Calendar className="w-5 h-5" />} accent="slate" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6 mb-6">
        <Card className="p-6">
          <h2 className="text-base font-bold text-slate-900 mb-4">Jobs by Employment Type</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={(data?.jobsByType || []).map((d) => ({ ...d, name: formatLabel(d.type) }))}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#4f46e5" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-6">
          <h2 className="text-base font-bold text-slate-900 mb-4">Applications by Status</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={(data?.applicationsByStatus || []).map((d) => ({ ...d, name: formatLabel(d.status) }))}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-12} textAnchor="end" />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#0ea5e9" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      <Card className="p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <ShieldAlert className="w-5 h-5 text-indigo-600" />
          <h2 className="text-base font-bold text-slate-900">Job Moderation Queue</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-slate-500 uppercase border-b border-slate-200">
                <th className="pb-3 font-semibold">Job Title</th>
                <th className="pb-3 font-semibold">Company</th>
                <th className="pb-3 font-semibold">Applicants</th>
                <th className="pb-3 font-semibold">Status</th>
                <th className="pb-3 font-semibold text-right">Moderation</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {jobs.map((job) => (
                <tr key={job.id} className="hover:bg-slate-50">
                  <td className="py-3 font-medium text-slate-900">{job.title}</td>
                  <td className="py-3 text-slate-600">{job.company?.name}</td>
                  <td className="py-3 text-slate-600">{job._count?.applications ?? 0}</td>
                  <td className="py-3"><StatusBadge status={job.status} /></td>
                  <td className="py-3 text-right space-x-2">
                    {job.status !== 'PUBLISHED' && (
                      <Button size="sm" variant="outline" onClick={() => handleModerate(job.id, 'PUBLISHED')}>
                        Approve
                      </Button>
                    )}
                    {job.status !== 'FLAGGED' && (
                      <Button size="sm" variant="ghost" className="text-amber-700" onClick={() => handleModerate(job.id, 'FLAGGED')}>
                        Flag
                      </Button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <Card className="p-6">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <h2 className="text-base font-bold text-slate-900">Recent Audit Logs</h2>
          <select
            value={auditFilter}
            onChange={(e) => setAuditFilter(e.target.value)}
            className="px-3 py-1.5 text-xs font-medium rounded-lg border border-slate-300 bg-white outline-none"
          >
            <option value="">All Entity Types</option>
            <option value="USER">User</option>
            <option value="JOB">Job</option>
            <option value="DATABASE">Database</option>
          </select>
        </div>
        <div className="space-y-2 text-xs">
          {auditLogs.length === 0 ? (
            <p className="text-slate-400 py-4 text-center">No audit logs found for this filter.</p>
          ) : (
            auditLogs.map((log) => (
              <div key={log.id} className="flex flex-wrap items-center justify-between gap-2 p-3 rounded-xl bg-slate-50 border border-slate-100">
                <div>
                  <span className="font-bold text-slate-900">{log.action}</span> ·{' '}
                  <span className="text-slate-600">{log.entityType}</span>
                  {log.details && <span className="text-slate-500"> — {log.details}</span>}
                </div>
                <span className="text-slate-400">{formatDate(log.createdAt)}</span>
              </div>
            ))
          )}
        </div>
      </Card>
    </DashboardLayout>
  );
};
