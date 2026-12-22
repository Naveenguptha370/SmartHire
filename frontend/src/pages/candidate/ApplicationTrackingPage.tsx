import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Calendar, Video, MapPin } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, Card, EmptyState, Skeleton } from '../../components/ui';
import { MatchScoreBadge, StatusBadge } from '../../components/shared/StatusBadge';
import { applicationApi } from '../../api/services.api';
import { Application } from '../../types';
import { useToast } from '../../context/ToastContext';
import { formatDate, formatDateTime, getApiErrorMessage } from '../../utils/format';

const STEPS = ['APPLIED', 'UNDER_REVIEW', 'SHORTLISTED', 'INTERVIEW_SCHEDULED', 'HIRED'];

export const ApplicationTrackingPage: React.FC = () => {
  const toast = useToast();
  const [apps, setApps] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const res = await applicationApi.listMine();
      setApps(res.data.data.applications);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleWithdraw = async (id: string) => {
    try {
      await applicationApi.withdraw(id);
      toast.info('Application withdrawn');
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  return (
    <DashboardLayout title="Application Tracking">
      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-40 w-full rounded-2xl" />
          ))}
        </div>
      ) : apps.length === 0 ? (
        <EmptyState
          icon={<Briefcase className="w-6 h-6" />}
          title="No applications yet"
          description="Apply to open positions to track your application progress and upcoming interviews."
          action={
            <Link to="/jobs">
              <Button>Find Jobs</Button>
            </Link>
          }
        />
      ) : (
        <div className="space-y-4">
          {apps.map((app) => {
            const stepIndex = STEPS.indexOf(app.status);
            const isClosed = app.status === 'REJECTED' || app.status === 'WITHDRAWN';
            return (
              <Card key={app.id} className="p-6">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <Link
                      to={`/jobs/${app.job.id}`}
                      className="text-base font-bold text-slate-900 hover:text-indigo-600"
                    >
                      {app.job.title}
                    </Link>
                    <p className="text-sm text-slate-600 font-medium">
                      {app.job.company.name} · {app.job.location}
                    </p>
                    <p className="text-xs text-slate-400 mt-1">Applied on {formatDate(app.appliedAt)}</p>
                  </div>
                  <div className="flex items-center gap-2.5">
                    {app.matchScore !== null && app.matchScore !== undefined && (
                      <MatchScoreBadge score={app.matchScore} />
                    )}
                    <StatusBadge status={app.status} />
                  </div>
                </div>

                {/* Progress Timeline */}
                {!isClosed && (
                  <div className="mt-5 grid grid-cols-5 gap-2">
                    {STEPS.map((step, i) => {
                      const done = stepIndex >= i;
                      return (
                        <div key={step} className="flex flex-col gap-1.5">
                          <div className={`h-1.5 rounded-full ${done ? 'bg-indigo-600' : 'bg-slate-200'}`} />
                          <span className={`text-[10px] font-semibold truncate ${done ? 'text-indigo-700' : 'text-slate-400'}`}>
                            {step.replace(/_/g, ' ')}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                )}

                {app.interviews && app.interviews.length > 0 && (
                  <div className="mt-4 p-3.5 rounded-xl bg-indigo-50/70 border border-indigo-100 space-y-2">
                    {app.interviews.map((iv) => (
                      <div key={iv.id} className="flex flex-wrap items-center justify-between gap-2 text-xs">
                        <div className="flex items-center gap-2 text-indigo-900 font-semibold">
                          <Calendar className="w-4 h-4 text-indigo-600" />
                          {formatDateTime(iv.scheduledAt)} ({iv.durationMins} mins · {iv.type})
                        </div>
                        <div className="flex items-center gap-2">
                          {iv.type === 'ONLINE' && iv.meetingLink && (
                            <a
                              href={iv.meetingLink}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 text-indigo-600 font-semibold hover:underline"
                            >
                              <Video className="w-3.5 h-3.5" /> Join Meeting
                            </a>
                          )}
                          {iv.type === 'OFFLINE' && iv.location && (
                            <span className="inline-flex items-center gap-1 text-slate-700">
                              <MapPin className="w-3.5 h-3.5" /> {iv.location}
                            </span>
                          )}
                          <StatusBadge status={iv.status} />
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {!isClosed && app.status !== 'HIRED' && (
                  <div className="mt-4 pt-3 border-t border-slate-100 flex justify-end">
                    <Button
                      size="sm"
                      variant="ghost"
                      className="text-rose-600 hover:bg-rose-50"
                      onClick={() => handleWithdraw(app.id)}
                    >
                      Withdraw Application
                    </Button>
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      )}
    </DashboardLayout>
  );
};
