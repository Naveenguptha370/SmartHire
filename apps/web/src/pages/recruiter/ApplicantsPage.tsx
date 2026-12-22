import { useState, useEffect } from 'react';
import { CalendarClock, Sparkles, X, Loader2 } from 'lucide-react';
import { api, getApiErrorMessage } from '../../lib/api';
import { Application } from '../../types';
import { formatLabel, matchScoreColor, statusBadgeClass, timeAgo } from '../../lib/utils';
import { useToast } from '../../context/ToastContext';

export function ApplicantsPage() {
  const { showToast } = useToast();
  const [applications, setApplications] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [scheduleTarget, setScheduleTarget] = useState<Application | null>(null);
  const [scheduling, setScheduling] = useState(false);
  const [interviewForm, setInterviewForm] = useState({
    scheduledAt: '',
    durationMinutes: 45,
    type: 'ONLINE',
    meetingLink: '',
    location: '',
  });

  const load = async () => {
    try {
      const res = await api.get('/applications/recruiter', {
        params: statusFilter !== 'ALL' ? { status: statusFilter } : undefined,
      });
      setApplications(res.data.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  const updateStatus = async (id: string, status: string) => {
    try {
      await api.patch(`/applications/${id}/status`, { status });
      setApplications((prev) => prev.map((a) => (a.id === id ? { ...a, status } : a)));
      showToast(`Candidate moved to ${formatLabel(status)}`, 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  const scheduleInterview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!scheduleTarget) return;
    setScheduling(true);
    try {
      await api.post('/interviews', {
        applicationId: scheduleTarget.id,
        ...interviewForm,
        durationMinutes: Number(interviewForm.durationMinutes),
      });
      showToast('Interview scheduled and candidate notified!', 'success');
      setScheduleTarget(null);
      setInterviewForm({ scheduledAt: '', durationMinutes: 45, type: 'ONLINE', meetingLink: '', location: '' });
      await load();
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    } finally {
      setScheduling(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Applicant Management</h1>
          <p className="text-sm text-slate-500 mt-1">Candidates are ranked by transparent resume-to-job match score.</p>
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="input-field !w-auto"
        >
          <option value="ALL">All Statuses</option>
          <option value="APPLIED">Applied</option>
          <option value="UNDER_REVIEW">Under Review</option>
          <option value="SHORTLISTED">Shortlisted</option>
          <option value="INTERVIEW_SCHEDULED">Interview Scheduled</option>
          <option value="HIRED">Hired</option>
          <option value="REJECTED">Rejected</option>
        </select>
      </div>

      {loading ? (
        <div className="card h-48 animate-pulse bg-slate-100" />
      ) : applications.length === 0 ? (
        <div className="card p-12 text-center text-sm text-slate-500">No applicants found for this filter.</div>
      ) : (
        <div className="space-y-4">
          {applications.map((app) => (
            <div key={app.id} className="card p-6 space-y-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <h3 className="text-lg font-bold text-slate-900">{app.candidate?.fullName}</h3>
                  <p className="text-sm text-slate-600">{app.candidate?.email} · Applied for <span className="font-semibold text-indigo-600">{app.job.title}</span></p>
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

              {app.coverLetter && (
                <p className="text-sm text-slate-600 bg-slate-50 rounded-lg p-3 border border-slate-100">
                  "{app.coverLetter}"
                </p>
              )}

              {app.resume?.resumeSkills && app.resume.resumeSkills.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {app.resume.resumeSkills.slice(0, 8).map((rs) => (
                    <span key={rs.skill.name} className="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-700">
                      {rs.skill.name}
                    </span>
                  ))}
                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-slate-100">
                <div className="flex flex-wrap gap-2">
                  <button onClick={() => updateStatus(app.id, 'SHORTLISTED')} className="btn-secondary !py-1.5 text-xs">
                    Shortlist
                  </button>
                  <button onClick={() => updateStatus(app.id, 'HIRED')} className="btn-secondary !py-1.5 text-xs text-emerald-700">
                    Mark Hired
                  </button>
                  <button onClick={() => updateStatus(app.id, 'REJECTED')} className="btn-secondary !py-1.5 text-xs text-rose-600">
                    Reject
                  </button>
                </div>

                <button
                  onClick={() => setScheduleTarget(app)}
                  className="btn-primary !py-1.5 text-xs"
                >
                  <CalendarClock className="h-3.5 w-3.5" />
                  Schedule Interview
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {scheduleTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold text-slate-900">Schedule Interview</h2>
              <button onClick={() => setScheduleTarget(null)} className="text-slate-400 hover:text-slate-700">
                <X className="h-5 w-5" />
              </button>
            </div>
            <p className="text-xs text-slate-500 mb-4">
              Candidate: <span className="font-semibold text-slate-800">{scheduleTarget.candidate?.fullName}</span> for {scheduleTarget.job.title}
            </p>
            <form onSubmit={scheduleInterview} className="space-y-4">
              <div>
                <label className="label-text">Date & Time *</label>
                <input
                  required
                  type="datetime-local"
                  className="input-field"
                  value={interviewForm.scheduledAt}
                  onChange={(e) => setInterviewForm({ ...interviewForm, scheduledAt: e.target.value })}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="label-text">Type</label>
                  <select
                    className="input-field"
                    value={interviewForm.type}
                    onChange={(e) => setInterviewForm({ ...interviewForm, type: e.target.value })}
                  >
                    <option value="ONLINE">Online</option>
                    <option value="IN_PERSON">In Person</option>
                    <option value="PHONE">Phone</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Duration (min)</label>
                  <input
                    type="number"
                    min={15}
                    max={240}
                    className="input-field"
                    value={interviewForm.durationMinutes}
                    onChange={(e) => setInterviewForm({ ...interviewForm, durationMinutes: Number(e.target.value) })}
                  />
                </div>
              </div>
              {interviewForm.type === 'ONLINE' ? (
                <div>
                  <label className="label-text">Meeting Link</label>
                  <input
                    className="input-field"
                    placeholder="https://meet.google.com/..."
                    value={interviewForm.meetingLink}
                    onChange={(e) => setInterviewForm({ ...interviewForm, meetingLink: e.target.value })}
                  />
                </div>
              ) : (
                <div>
                  <label className="label-text">Location / Address</label>
                  <input
                    className="input-field"
                    value={interviewForm.location}
                    onChange={(e) => setInterviewForm({ ...interviewForm, location: e.target.value })}
                  />
                </div>
              )}
              <div className="flex justify-end gap-3 pt-2">
                <button type="button" onClick={() => setScheduleTarget(null)} className="btn-secondary">Cancel</button>
                <button type="submit" disabled={scheduling} className="btn-primary">
                  {scheduling && <Loader2 className="h-4 w-4 animate-spin" />}
                  Confirm Interview
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
