import React, { useEffect, useState } from 'react';
import { Plus, Pencil, Trash2, Sparkles, Briefcase } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Badge, Button, Card, EmptyState, Modal, Skeleton } from '../../components/ui';
import { StatusBadge } from '../../components/shared/StatusBadge';
import { jobApi } from '../../api/job.api';
import { matchingApi } from '../../api/services.api';
import { Job } from '../../types';
import { useToast } from '../../context/ToastContext';
import { formatDate, formatLabel, formatSalaryRange, getApiErrorMessage } from '../../utils/format';

const EMPTY_FORM = {
  title: '',
  description: '',
  requirements: '',
  responsibilities: '',
  location: '',
  salaryMin: '',
  salaryMax: '',
  experienceMin: '0',
  experienceMax: '',
  employmentType: 'FULL_TIME',
  status: 'PUBLISHED',
  skills: '',
};

export const JobManagementPage: React.FC = () => {
  const toast = useToast();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [extracting, setExtracting] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await jobApi.listMine();
      setJobs(res.data.data.jobs);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const openCreate = () => {
    setEditingId(null);
    setForm(EMPTY_FORM);
    setModalOpen(true);
  };

  const openEdit = (job: Job) => {
    setEditingId(job.id);
    setForm({
      title: job.title,
      description: job.description,
      requirements: job.requirements || '',
      responsibilities: job.responsibilities || '',
      location: job.location,
      salaryMin: job.salaryMin ? String(job.salaryMin) : '',
      salaryMax: job.salaryMax ? String(job.salaryMax) : '',
      experienceMin: String(job.experienceMin ?? 0),
      experienceMax: job.experienceMax ? String(job.experienceMax) : '',
      employmentType: job.employmentType,
      status: job.status === 'FLAGGED' ? 'CLOSED' : job.status,
      skills: job.skills.map((s) => s.skill.name).join(', '),
    });
    setModalOpen(true);
  };

  const handleExtractSkills = async () => {
    if (!form.description.trim()) {
      toast.info('Enter a job description first.');
      return;
    }
    setExtracting(true);
    try {
      const res = await matchingApi.analyzeJob({
        title: form.title,
        description: `${form.description}\n${form.requirements}`,
      });
      const detected = res.data.data.analysis.extractedSkills.map((s) => s.name);
      if (detected.length > 0) {
        setForm((prev) => ({ ...prev, skills: detected.join(', ') }));
        toast.success(`Detected ${detected.length} skills!`);
      } else {
        toast.info('No catalog skills found in description.');
      }
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setExtracting(false);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    const payload = {
      title: form.title,
      description: form.description,
      requirements: form.requirements || null,
      responsibilities: form.responsibilities || null,
      location: form.location,
      salaryMin: form.salaryMin ? Number(form.salaryMin) : null,
      salaryMax: form.salaryMax ? Number(form.salaryMax) : null,
      experienceMin: Number(form.experienceMin) || 0,
      experienceMax: form.experienceMax ? Number(form.experienceMax) : null,
      employmentType: form.employmentType,
      status: form.status,
      skills: form.skills
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean),
    };

    try {
      if (editingId) {
        await jobApi.update(editingId, payload);
        toast.success('Job updated successfully');
      } else {
        await jobApi.create(payload);
        toast.success('Job posted successfully');
      }
      setModalOpen(false);
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleToggleStatus = async (job: Job) => {
    const nextStatus = job.status === 'PUBLISHED' ? 'CLOSED' : 'PUBLISHED';
    try {
      await jobApi.update(job.id, { status: nextStatus });
      toast.success(`Job ${nextStatus === 'PUBLISHED' ? 'published' : 'closed'}`);
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await jobApi.remove(id);
      toast.info('Job deleted');
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  return (
    <DashboardLayout title="Job Management">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-6">
        <p className="text-sm text-slate-600">Create, edit, publish, and close your company's job postings.</p>
        <Button icon={<Plus className="w-4 h-4" />} onClick={openCreate}>
          Create Job Posting
        </Button>
      </div>

      {loading ? (
        <Skeleton className="h-64 w-full rounded-2xl" />
      ) : jobs.length === 0 ? (
        <EmptyState
          icon={<Briefcase className="w-6 h-6" />}
          title="No job postings yet"
          description="Create your first job posting to start receiving matched candidate applications."
          action={<Button onClick={openCreate}>Create Job</Button>}
        />
      ) : (
        <div className="space-y-4">
          {jobs.map((job) => (
            <Card key={job.id} className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="space-y-1.5 min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-base font-bold text-slate-900">{job.title}</h3>
                  <StatusBadge status={job.status} />
                </div>
                <p className="text-xs text-slate-500">
                  {job.location} · {formatLabel(job.employmentType)} · {formatSalaryRange(job.salaryMin, job.salaryMax, job.currency)} · Posted {formatDate(job.createdAt)}
                </p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {job.skills.slice(0, 6).map((js) => (
                    <Badge key={js.id} variant="indigo">
                      {js.skill.name}
                    </Badge>
                  ))}
                </div>
                <p className="text-xs font-medium text-slate-600 pt-1">
                  {job._count?.applications ?? 0} applicants · {job.viewsCount} views
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2 shrink-0">
                <Button size="sm" variant="outline" onClick={() => handleToggleStatus(job)}>
                  {job.status === 'PUBLISHED' ? 'Close' : 'Publish'}
                </Button>
                <Button size="sm" variant="outline" icon={<Pencil className="w-3.5 h-3.5" />} onClick={() => openEdit(job)}>
                  Edit
                </Button>
                <Button
                  size="sm"
                  variant="ghost"
                  className="text-rose-600 hover:bg-rose-50"
                  icon={<Trash2 className="w-3.5 h-3.5" />}
                  onClick={() => handleDelete(job.id)}
                >
                  Delete
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title={editingId ? 'Edit Job Posting' : 'Create Job Posting'}
        maxWidth="max-w-2xl"
      >
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div className="sm:col-span-2">
              <label className="block text-sm font-medium text-slate-700 mb-1">Job Title *</label>
              <input
                required
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                placeholder="e.g. Senior Backend Engineer"
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Location *</label>
              <input
                required
                value={form.location}
                onChange={(e) => setForm({ ...form, location: e.target.value })}
                placeholder="Remote / Austin, TX"
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Employment Type</label>
              <select
                value={form.employmentType}
                onChange={(e) => setForm({ ...form, employmentType: e.target.value })}
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 bg-white focus:border-indigo-500 outline-none"
              >
                <option value="FULL_TIME">Full-Time</option>
                <option value="REMOTE">Remote</option>
                <option value="CONTRACT">Contract</option>
                <option value="PART_TIME">Part-Time</option>
                <option value="INTERNSHIP">Internship</option>
              </select>
            </div>
          </div>

          <div className="grid sm:grid-cols-4 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Min Salary ($)</label>
              <input
                type="number"
                value={form.salaryMin}
                onChange={(e) => setForm({ ...form, salaryMin: e.target.value })}
                className="w-full px-3 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Max Salary ($)</label>
              <input
                type="number"
                value={form.salaryMax}
                onChange={(e) => setForm({ ...form, salaryMax: e.target.value })}
                className="w-full px-3 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Min Exp (yrs)</label>
              <input
                type="number"
                min={0}
                value={form.experienceMin}
                onChange={(e) => setForm({ ...form, experienceMin: e.target.value })}
                className="w-full px-3 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Status</label>
              <select
                value={form.status}
                onChange={(e) => setForm({ ...form, status: e.target.value })}
                className="w-full px-3 py-2 text-sm rounded-xl border border-slate-300 bg-white outline-none"
              >
                <option value="PUBLISHED">Published</option>
                <option value="DRAFT">Draft</option>
                <option value="CLOSED">Closed</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Description *</label>
            <textarea
              required
              rows={4}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Describe the role, team, and impact (min 20 characters)..."
              className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Requirements</label>
            <textarea
              rows={2}
              value={form.requirements}
              onChange={(e) => setForm({ ...form, requirements: e.target.value })}
              className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
            />
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="text-sm font-medium text-slate-700">Required Skills (comma-separated)</label>
              <button
                type="button"
                onClick={handleExtractSkills}
                disabled={extracting}
                className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-800"
              >
                <Sparkles className="w-3.5 h-3.5" />
                {extracting ? 'Extracting...' : 'Auto-extract from description'}
              </button>
            </div>
            <input
              value={form.skills}
              onChange={(e) => setForm({ ...form, skills: e.target.value })}
              placeholder="TypeScript, React, Node.js, PostgreSQL"
              className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="outline" onClick={() => setModalOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={saving}>
              {editingId ? 'Save Changes' : 'Publish Job'}
            </Button>
          </div>
        </form>
      </Modal>
    </DashboardLayout>
  );
};
