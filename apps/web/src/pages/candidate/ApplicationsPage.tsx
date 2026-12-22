import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, CalendarClock, ExternalLink, Sparkles } from 'lucide-react';
import { api, getApiErrorMessage } from '../../lib/api';
import { Application } from '../../types';
import { formatLabel, matchScoreColor, statusBadgeClass, timeAgo } from '../../lib/utils';
import { useToast } from '../../context/ToastContext';

const TIMELINE_STEPS = ['APPLIED', 'UNDER_REVIEW', 'SHORTLISTED', 'INTERVIEW_SCHEDULED', 'HIRED'];

export function ApplicationsPage() {
  const { showToast } = useToast();
  const [applications, setApplications] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const res = await api.get('/applications/me');
      setApplications(res.data.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const withdraw = async (id: string) => {
    try {
      await api.patch(`/applications/${id}/withdraw`);
      setApplications((prev) => prev.map((a) => (a.id === id ? { ...a, status: 'WITHDRAWN' } : a)));
      showToast('Application withdrawn', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Application Tracking</h1>
        <p className="text-sm text-slate-500 mt-1">Monitor progress, upcoming interviews, and match scores for your submitted applications.</p>
      </div>

      {loading ? (
        <div className="card h-48 animate-pulse bg-slate-100" />
      ) : applications.length === 0 ? (
        <div className="card p-12 text-center">
          <Briefcase className="h-10 w-10 text-slate-300 mx-auto mb-3" />
          <h3 className="font-semibold text-slate-900">No applications yet</h3>
          <p className="text-sm text-slate-500 mt-1">Browse open roles and submit your first application.</p>
          <Link to="/jobs" className="btn-primary mt-5">Browse Jobs</Link>
        </div>
      ) : (
        <div className="space-y-4">
          {applications.map((app) => {
            const currentIdx = TIMELINE_STEPS.indexOf(app.status);
            return (
              <div key={app.id} className="card p-6 space-y-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <Link to={`/jobs/${app.job.id}`} className="text-lg font-bold text-slate-900 hover:text-indigo-600">
                      {app.job.title}
                    </Link>
                    <p className="text-sm text-indigo-600 font-medium">{app.job.company?.name} · {app.job.location}</p>
                    <p className="text-xs text-slate-400 mt-1">Applied {timeAgo(app.createdAt)}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    {typeof app.matchScore === 'number' && (
                      <span className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-bold ${matchScoreColor(app.matchScore)}`}>
                        <Sparkles className="h-3 w-3" /> {app.matchScore}% Match
                      </span>
                    )}
                    <span className={`rounded-full px-3 py-1 text-xs font-semibold ring-1 ring-inset ${statusBadgeClass(app.status)}`}>
                      {formatLabel(app.status)}
                    </span>
                  </div>
                </div>

                {/* Progress timeline */}
                {!['REJECTED', 'WITHDRAWN'].includes(app.status) && (
                  <div className="flex items-center gap-1.5 overflow-x-auto py-1">
                    {TIMELINE_STEPS.map((step, idx) => (
                      <div key={step} className="flex items-center gap-1.5 shrink-0">
                        <span
                          className={`rounded-full px-2.5 py-1 text-[11px] font-semibold ${
                            idx <= currentIdx
                              ? 'bg-indigo-600 text-white'
                              : 'bg-slate-100 text-slate-400'
                          }`}
                        >
                          {formatLabel(step)}
                        </span>
                        {idx < TIMELINE_STEPS.length - 1 && (
                          <div className={`h-0.5 w-4 ${idx < currentIdx ? 'bg-indigo-600' : 'bg-slate-200'}`} />
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {/* Scheduled Interviews */}
                {app.interviews && app.interviews.length > 0 && (
                  <div className="rounded-xl bg-indigo-50/70 border border-indigo-100 p-4 space-y-2">
                    {app.interviews.map((iv) => (
                      <div key={iv.id} className="flex flex-wrap items-center justify-between gap-2 text-xs">
                        <div className="flex items-center gap-2 text-indigo-900 font-semibold">
                          <CalendarClock className="h-4 w-4 text-indigo-600" />
                          <span>
                            {formatLabel(iv.type)} Interview · {new Date(iv.scheduledAt).toLocaleString()} ({iv.durationMinutes} min)
                          </span>
                        </div>
                        {iv.meetingLink && (
                          <a
                            href={iv.meetingLink}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-indigo-700 font-semibold hover:underline"
                          >
                            Join Link <ExternalLink className="h-3 w-3" />
                          </a>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                <div className="flex items-center justify-between pt-2 border-t border-slate-100">
                  <Link to={`/jobs/${app.job.id}`} className="text-xs font-semibold text-indigo-600 hover:underline">
                    View Job Posting →
                  </Link>
                  {!['HIRED', 'WITHDRAWN', 'REJECTED'].includes(app.status) && (
                    <button
                      onClick={() => withdraw(app.id)}
                      className="text-xs font-semibold text-rose-600 hover:underline"
                    >
                      Withdraw Application
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
