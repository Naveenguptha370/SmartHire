import React, { useEffect, useState } from 'react';
import { Users, Calendar, FileText, Download } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Badge, Button, Card, EmptyState, Modal, Skeleton } from '../../components/ui';
import { MatchScoreBadge, StatusBadge } from '../../components/shared/StatusBadge';
import { applicationApi, interviewApi } from '../../api/services.api';
import { Application } from '../../types';
import { useToast } from '../../context/ToastContext';
import { formatDate, getApiErrorMessage } from '../../utils/format';
import { exportApplicantsToCsv } from '../../utils/csv';

export const ApplicantManagementPage: React.FC = () => {
  const toast = useToast();
  const [apps, setApps] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedResumeApp, setSelectedResumeApp] = useState<Application | null>(null);
  const [interviewApp, setInterviewApp] = useState<Application | null>(null);
  const [ivForm, setIvForm] = useState({
    scheduledAt: '',
    durationMins: 45,
    type: 'ONLINE' as 'ONLINE' | 'OFFLINE',
    meetingLink: 'https://meet.google.com/new',
    location: '',
    interviewer: '',
  });
  const [scheduling, setScheduling] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await applicationApi.listForRecruiter();
      setApps(res.data.data.applications);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleStatusChange = async (id: string, status: string) => {
    try {
      await applicationApi.updateStatus(id, { status });
      toast.success(`Candidate marked as ${status.replace(/_/g, ' ')}`);
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleSchedule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!interviewApp) return;
    setScheduling(true);
    try {
      await interviewApi.schedule({
        applicationId: interviewApp.id,
        scheduledAt: ivForm.scheduledAt,
        durationMins: Number(ivForm.durationMins) || 45,
        type: ivForm.type,
        meetingLink: ivForm.type === 'ONLINE' ? ivForm.meetingLink : undefined,
        location: ivForm.type === 'OFFLINE' ? ivForm.location : undefined,
        interviewer: ivForm.interviewer || undefined,
      });
      toast.success('Interview scheduled & candidate notified!');
      setInterviewApp(null);
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setScheduling(false);
    }
  };

  return (
    <DashboardLayout title="Applicant Management">
      {apps.length > 0 && (
        <div className="flex justify-end mb-4">
          <Button
            size="sm"
            variant="outline"
            icon={<Download className="w-4 h-4" />}
            onClick={() => exportApplicantsToCsv(apps)}
          >
            Export CSV
          </Button>
        </div>
      )}
      {loading ? (
        <Skeleton className="h-64 w-full rounded-2xl" />
      ) : apps.length === 0 ? (
        <EmptyState
          icon={<Users className="w-6 h-6" />}
          title="No applicants yet"
          description="Applicants who apply to your published jobs will appear here sorted by match score."
        />
      ) : (
        <div className="space-y-4">
          {apps.map((app) => (
            <Card key={app.id} className="p-5">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-base font-bold text-slate-900">{app.candidate?.user?.fullName}</h3>
                    {app.matchScore !== null && app.matchScore !== undefined && (
                      <MatchScoreBadge score={app.matchScore} />
                    )}
                    <StatusBadge status={app.status} />
                  </div>
                  <p className="text-xs text-slate-600 mt-0.5">
                    {app.candidate?.user?.email} · Applied for <span className="font-semibold">{app.job.title}</span> on {formatDate(app.appliedAt)}
                  </p>
                  {app.coverLetter && (
                    <p className="mt-2.5 text-sm text-slate-700 bg-slate-50 rounded-xl p-3 border border-slate-100">
                      "{app.coverLetter}"
                    </p>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {app.resume && (
                    <Button
                      size="sm"
                      variant="outline"
                      icon={<FileText className="w-3.5 h-3.5" />}
                      onClick={() => setSelectedResumeApp(app)}
                    >
                      Resume
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="outline"
                    icon={<Calendar className="w-3.5 h-3.5" />}
                    onClick={() => setInterviewApp(app)}
                  >
                    Interview
                  </Button>
                  <select
                    value={app.status}
                    onChange={(e) => handleStatusChange(app.id, e.target.value)}
                    className="px-3 py-1.5 text-xs font-medium rounded-lg border border-slate-300 bg-white focus:border-indigo-500 outline-none"
                  >
                    <option value="APPLIED" disabled>Applied</option>
                    <option value="UNDER_REVIEW">Under Review</option>
                    <option value="SHORTLISTED">Shortlisted</option>
                    <option value="INTERVIEW_SCHEDULED">Interview Scheduled</option>
                    <option value="HIRED">Hired</option>
                    <option value="REJECTED">Rejected</option>
                  </select>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Resume Preview Modal */}
      <Modal
        open={Boolean(selectedResumeApp)}
        onClose={() => setSelectedResumeApp(null)}
        title={`Resume — ${selectedResumeApp?.candidate?.user?.fullName}`}
        maxWidth="max-w-2xl"
      >
        {selectedResumeApp?.resume && (
          <div className="space-y-4">
            <p className="text-xs text-slate-500">File: {selectedResumeApp.resume.originalName}</p>
            <div>
              <p className="text-xs font-semibold text-slate-700 mb-2">Extracted Skills</p>
              <div className="flex flex-wrap gap-1.5">
                {selectedResumeApp.resume.skills?.map((s) => (
                  <Badge key={s.id} variant="indigo">
                    {s.skill.name}
                  </Badge>
                ))}
              </div>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-700 mb-2">Extracted Text</p>
              <pre className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 whitespace-pre-wrap max-h-80 overflow-y-auto font-sans">
                {selectedResumeApp.resume.extractedText}
              </pre>
            </div>
          </div>
        )}
      </Modal>

      {/* Schedule Interview Modal */}
      <Modal
        open={Boolean(interviewApp)}
        onClose={() => setInterviewApp(null)}
        title={`Schedule Interview — ${interviewApp?.candidate?.user?.fullName}`}
      >
        <form onSubmit={handleSchedule} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Date & Time *</label>
            <input
              required
              type="datetime-local"
              value={ivForm.scheduledAt}
              onChange={(e) => setIvForm({ ...ivForm, scheduledAt: e.target.value })}
              className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Type</label>
              <select
                value={ivForm.type}
                onChange={(e) => setIvForm({ ...ivForm, type: e.target.value as 'ONLINE' | 'OFFLINE' })}
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 bg-white outline-none"
              >
                <option value="ONLINE">Online</option>
                <option value="OFFLINE">Offline / On-site</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Duration (mins)</label>
              <input
                type="number"
                min={15}
                max={240}
                value={ivForm.durationMins}
                onChange={(e) => setIvForm({ ...ivForm, durationMins: Number(e.target.value) })}
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
          </div>

          {ivForm.type === 'ONLINE' ? (
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Meeting Link</label>
              <input
                value={ivForm.meetingLink}
                onChange={(e) => setIvForm({ ...ivForm, meetingLink: e.target.value })}
                placeholder="https://meet.google.com/..."
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
          ) : (
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Office Location</label>
              <input
                value={ivForm.location}
                onChange={(e) => setIvForm({ ...ivForm, location: e.target.value })}
                placeholder="HQ Building, Floor 3"
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Interviewer(s)</label>
            <input
              value={ivForm.interviewer}
              onChange={(e) => setIvForm({ ...ivForm, interviewer: e.target.value })}
              placeholder="Elena Rostova & Hiring Manager"
              className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="outline" onClick={() => setInterviewApp(null)}>
              Cancel
            </Button>
            <Button type="submit" loading={scheduling}>
              Schedule Interview
            </Button>
          </div>
        </form>
      </Modal>
    </DashboardLayout>
  );
};
