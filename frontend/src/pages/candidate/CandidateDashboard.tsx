import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Briefcase,
  Clock,
  CheckCircle2,
  XCircle,
  Bookmark,
  FileText,
  Sparkles,
  ArrowRight,
  Calendar,
} from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, Card, EmptyState, Skeleton, StatCard } from '../../components/ui';
import { MatchScoreBadge, StatusBadge } from '../../components/shared/StatusBadge';
import { candidateApi, CandidateDashboardData } from '../../api/candidate.api';
import { matchingApi } from '../../api/services.api';
import { Job, MatchResult } from '../../types';
import { formatDateTime, formatLabel } from '../../utils/format';

export const CandidateDashboard: React.FC = () => {
  const [data, setData] = useState<CandidateDashboardData | null>(null);
  const [recs, setRecs] = useState<{ job: Job; match: MatchResult }[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([candidateApi.getDashboard(), matchingApi.recommendations(4)])
      .then(([dashRes, recRes]) => {
        setData(dashRes.data.data);
        setRecs(recRes.data.data.recommendations);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <DashboardLayout title="Candidate Dashboard">
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-28 w-full rounded-2xl" />
          ))}
        </div>
        <Skeleton className="h-64 w-full rounded-2xl" />
      </DashboardLayout>
    );
  }

  const stats = data?.stats;

  return (
    <DashboardLayout title="Candidate Dashboard">
      {/* Stats */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
        <StatCard
          label="Applications"
          value={stats?.totalApplications ?? 0}
          icon={<Briefcase className="w-5 h-5" />}
          accent="indigo"
        />
        <StatCard
          label="Pending"
          value={stats?.pendingApplications ?? 0}
          icon={<Clock className="w-5 h-5" />}
          accent="amber"
        />
        <StatCard
          label="Shortlisted"
          value={stats?.shortlistedApplications ?? 0}
          icon={<CheckCircle2 className="w-5 h-5" />}
          accent="emerald"
        />
        <StatCard
          label="Rejected"
          value={stats?.rejectedApplications ?? 0}
          icon={<XCircle className="w-5 h-5" />}
          accent="rose"
        />
        <StatCard
          label="Saved Jobs"
          value={stats?.savedJobs ?? 0}
          icon={<Bookmark className="w-5 h-5" />}
          accent="sky"
        />
      </div>

      {/* Profile Completion Bar */}
      <Card className="p-5 mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-indigo-50/80 to-white border-indigo-100">
        <div className="flex-1">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm font-bold text-slate-900">Profile Completion</p>
            <span className="text-sm font-extrabold text-indigo-600">{stats?.profileCompletion ?? 0}%</span>
          </div>
          <div className="w-full h-2.5 bg-slate-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-indigo-600 rounded-full transition-all duration-500"
              style={{ width: `${stats?.profileCompletion ?? 0}%` }}
            />
          </div>
          <p className="mt-2 text-xs text-slate-600">
            {stats?.resumesCount ? `${stats.resumesCount} resume(s) uploaded.` : 'Upload a resume to unlock higher match accuracy.'}
          </p>
        </div>
        <div className="flex gap-2 shrink-0">
          <Link to="/candidate/resumes">
            <Button variant="outline" size="sm" icon={<FileText className="w-4 h-4" />}>
              Resumes
            </Button>
          </Link>
          <Link to="/candidate/profile">
            <Button size="sm">Complete Profile</Button>
          </Link>
        </div>
      </Card>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Recent Applications */}
        <Card className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Recent Activity</h2>
            <Link to="/candidate/applications" className="text-xs font-semibold text-indigo-600 hover:underline">
              View all →
            </Link>
          </div>
          {!data?.recentApplications.length ? (
            <EmptyState
              icon={<Briefcase className="w-5 h-5" />}
              title="No applications yet"
              description="Browse jobs and apply to start tracking your status timeline."
              action={
                <Link to="/jobs">
                  <Button size="sm">Browse Jobs</Button>
                </Link>
              }
            />
          ) : (
            <div className="divide-y divide-slate-100">
              {data.recentApplications.map((app) => (
                <div key={app.id} className="py-3.5 flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <Link
                      to={`/jobs/${app.job.id}`}
                      className="text-sm font-semibold text-slate-900 hover:text-indigo-600 truncate block"
                    >
                      {app.job.title}
                    </Link>
                    <p className="text-xs text-slate-500">
                      {app.job.company.name} · {formatLabel(app.job.employmentType)}
                    </p>
                    {app.interviews && app.interviews[0] && (
                      <p className="mt-1 inline-flex items-center gap-1 text-[11px] font-medium text-indigo-600">
                        <Calendar className="w-3 h-3" /> Interview: {formatDateTime(app.interviews[0].scheduledAt)}
                      </p>
                    )}
                  </div>
                  <div className="flex flex-col items-end gap-1.5 shrink-0">
                    <StatusBadge status={app.status} />
                    {app.matchScore !== null && app.matchScore !== undefined && (
                      <span className="text-[11px] font-medium text-slate-500">{app.matchScore}% match</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* AI Recommended Jobs */}
        <Card className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-indigo-600" /> Recommended Jobs
            </h2>
            <Link to="/jobs" className="text-xs font-semibold text-indigo-600 hover:underline">
              Explore more →
            </Link>
          </div>
          {recs.length === 0 ? (
            <EmptyState
              icon={<Sparkles className="w-5 h-5" />}
              title="No new recommendations"
              description="You've applied to all current matches or no jobs are published yet."
            />
          ) : (
            <div className="space-y-3">
              {recs.map(({ job, match }) => (
                <Link
                  key={job.id}
                  to={`/jobs/${job.id}`}
                  className="block p-4 rounded-xl border border-slate-200 hover:border-indigo-300 hover:bg-indigo-50/30 transition-all"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm font-semibold text-slate-900 truncate">{job.title}</p>
                      <p className="text-xs text-slate-500">
                        {job.company.name} · {job.location}
                      </p>
                    </div>
                    <MatchScoreBadge score={match.overallScore} />
                  </div>
                  <div className="mt-2 flex items-center justify-between text-xs text-slate-500">
                    <span>
                      {match.matchingSkills.length} matching skill{match.matchingSkills.length === 1 ? '' : 's'}
                    </span>
                    <span className="inline-flex items-center gap-1 text-indigo-600 font-semibold">
                      View <ArrowRight className="w-3 h-3" />
                    </span>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </Card>
      </div>
    </DashboardLayout>
  );
};
