import { useState, useEffect } from 'react';
import { CalendarClock, ExternalLink } from 'lucide-react';
import { api, getApiErrorMessage } from '../../lib/api';
import { Interview } from '../../types';
import { formatLabel, statusBadgeClass } from '../../lib/utils';
import { useToast } from '../../context/ToastContext';

export function InterviewsPage() {
  const { showToast } = useToast();
  const [interviews, setInterviews] = useState<Interview[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const res = await api.get('/interviews');
      setInterviews(res.data.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const updateInterview = async (id: string, status: string) => {
    try {
      await api.patch(`/interviews/${id}`, { status });
      setInterviews((prev) => prev.map((iv) => (iv.id === id ? { ...iv, status: status as Interview['status'] } : iv)));
      showToast('Interview status updated', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Interview Management</h1>
        <p className="text-sm text-slate-500 mt-1">Track upcoming online, phone, and in-person interviews.</p>
      </div>

      {loading ? (
        <div className="card h-40 animate-pulse bg-slate-100" />
      ) : interviews.length === 0 ? (
        <div className="card p-12 text-center">
          <CalendarClock className="h-10 w-10 text-slate-300 mx-auto mb-3" />
          <p className="text-sm text-slate-500">No interviews scheduled yet.</p>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {interviews.map((iv) => (
            <div key={iv.id} className="card p-5 space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="font-bold text-slate-900">{iv.application?.candidate?.fullName}</h3>
                  <p className="text-xs text-indigo-600 font-medium">{iv.application?.job?.title}</p>
                </div>
                <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ring-1 ring-inset ${statusBadgeClass(iv.status)}`}>
                  {formatLabel(iv.status)}
                </span>
              </div>

              <div className="text-xs text-slate-600 space-y-1">
                <p><strong>When:</strong> {new Date(iv.scheduledAt).toLocaleString()} ({iv.durationMinutes} min)</p>
                <p><strong>Type:</strong> {formatLabel(iv.type)}</p>
                {iv.meetingLink && (
                  <a href={iv.meetingLink} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-indigo-600 font-semibold hover:underline">
                    Join Meeting <ExternalLink className="h-3 w-3" />
                  </a>
                )}
              </div>

              <div className="flex gap-2 pt-2 border-t border-slate-100">
                <button onClick={() => updateInterview(iv.id, 'COMPLETED')} className="btn-secondary !py-1 text-xs">
                  Mark Completed
                </button>
                <button onClick={() => updateInterview(iv.id, 'CANCELLED')} className="btn-secondary !py-1 text-xs text-rose-600">
                  Cancel
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
