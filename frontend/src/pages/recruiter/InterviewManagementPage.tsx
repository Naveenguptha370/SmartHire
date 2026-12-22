import React, { useEffect, useState } from 'react';
import { Calendar, Video, MapPin, MessageSquare, Download } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, Card, EmptyState, Modal, Skeleton } from '../../components/ui';
import { StatusBadge } from '../../components/shared/StatusBadge';
import { interviewApi } from '../../api/services.api';
import { Interview } from '../../types';
import { useToast } from '../../context/ToastContext';
import { formatDateTime, getApiErrorMessage } from '../../utils/format';
import { downloadInterviewIcs } from '../../utils/calendar';

export const InterviewManagementPage: React.FC = () => {
  const toast = useToast();
  const [interviews, setInterviews] = useState<Interview[]>([]);
  const [loading, setLoading] = useState(true);
  const [active, setActive] = useState<Interview | null>(null);
  const [feedback, setFeedback] = useState('');
  const [status, setStatus] = useState('COMPLETED');
  const [rating, setRating] = useState(4);
  const [saving, setSaving] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await interviewApi.list();
      setInterviews(res.data.data.interviews);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const openUpdate = (iv: Interview) => {
    setActive(iv);
    setStatus(iv.status);
    setFeedback(iv.feedback || '');
    setRating(iv.rating || 4);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!active) return;
    setSaving(true);
    try {
      await interviewApi.update(active.id, { status, feedback, rating: Number(rating) });
      toast.success('Interview updated');
      setActive(null);
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <DashboardLayout title="Interview Management">
      {loading ? (
        <Skeleton className="h-64 w-full rounded-2xl" />
      ) : interviews.length === 0 ? (
        <EmptyState
          icon={<Calendar className="w-6 h-6" />}
          title="No interviews scheduled"
          description="Schedule interviews directly from the Applicant Management page."
        />
      ) : (
        <div className="space-y-4">
          {interviews.map((iv) => (
            <Card key={iv.id} className="p-5 flex flex-wrap items-start justify-between gap-4">
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-base font-bold text-slate-900">
                    {iv.application?.candidate?.user?.fullName || 'Candidate'}
                  </h3>
                  <StatusBadge status={iv.status} />
                </div>
                <p className="text-sm text-slate-600">{iv.application?.job?.title}</p>
                <div className="flex flex-wrap items-center gap-4 text-xs text-slate-500">
                  <span className="inline-flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5" /> {formatDateTime(iv.scheduledAt)} ({iv.durationMins}m)
                  </span>
                  {iv.type === 'ONLINE' && iv.meetingLink && (
                    <a
                      href={iv.meetingLink}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-indigo-600 font-semibold hover:underline"
                    >
                      <Video className="w-3.5 h-3.5" /> Join Link
                    </a>
                  )}
                  {iv.type === 'OFFLINE' && iv.location && (
                    <span className="inline-flex items-center gap-1">
                      <MapPin className="w-3.5 h-3.5" /> {iv.location}
                    </span>
                  )}
                </div>
                {iv.feedback && (
                  <p className="mt-2 text-xs text-slate-700 bg-slate-50 p-2.5 rounded-lg border border-slate-100">
                    <strong>Feedback ({iv.rating}/5):</strong> {iv.feedback}
                  </p>
                )}
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Button size="sm" variant="ghost" icon={<Download className="w-3.5 h-3.5" />} onClick={() => downloadInterviewIcs(iv)}>
                  .ics
                </Button>
                <Button size="sm" variant="outline" icon={<MessageSquare className="w-3.5 h-3.5" />} onClick={() => openUpdate(iv)}>
                  Update / Feedback
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={Boolean(active)} onClose={() => setActive(null)} title="Update Interview & Feedback">
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Status</label>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value)}
                className="w-full px-3 py-2 text-sm rounded-xl border border-slate-300 bg-white outline-none"
              >
                <option value="SCHEDULED">Scheduled</option>
                <option value="RESCHEDULED">Rescheduled</option>
                <option value="COMPLETED">Completed</option>
                <option value="CANCELLED">Cancelled</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Rating (1–5)</label>
              <input
                type="number"
                min={1}
                max={5}
                value={rating}
                onChange={(e) => setRating(Number(e.target.value))}
                className="w-full px-3 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Feedback Notes</label>
            <textarea
              rows={4}
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              placeholder="Capture technical assessment and communication notes..."
              className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="outline" onClick={() => setActive(null)}>
              Cancel
            </Button>
            <Button type="submit" loading={saving}>
              Save Update
            </Button>
          </div>
        </form>
      </Modal>
    </DashboardLayout>
  );
};
