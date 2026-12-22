import { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, X, Loader2 } from 'lucide-react';
import { api, getApiErrorMessage } from '../../lib/api';
import { Job } from '../../types';
import { formatLabel, formatSalary, statusBadgeClass } from '../../lib/utils';
import { useToast } from '../../context/ToastContext';

const emptyForm = {
  title: '',
  location: 'Remote',
  employmentType: 'FULL_TIME',
  status: 'PUBLISHED',
  salaryMin: '',
  salaryMax: '',
  experienceMin: 0,
  isRemote: true,
  skillsText: '',
  description: '',
  responsibilities: '',
  requirements: '',
};

export function ManageJobsPage() {
  const { showToast } = useToast();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState(emptyForm);

  const loadJobs = async () => {
    try {
      const res = await api.get('/jobs/recruiter/mine');
      setJobs(res.data.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
  }, []);

  const openCreate = () => {
    setEditingId(null);
    setForm(emptyForm);
    setModalOpen(true);
  };

  const openEdit = (job: Job) => {
    setEditingId(job.id);
    setForm({
      title: job.title,
      location: job.location,
      employmentType: job.employmentType,
      status: job.status,
      salaryMin: job.salaryMin ? String(job.salaryMin) : '',
      salaryMax: job.salaryMax ? String(job.salaryMax) : '',
      experienceMin: job.experienceMin,
      isRemote: job.isRemote,
      skillsText: job.skills.join(', '),
      description: job.description,
      responsibilities: job.responsibilities || '',
      requirements: job.requirements || '',
    });
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = {
        title: form.title,
        location: form.location,
        employmentType: form.employmentType,
        status: form.status,
        salaryMin: form.salaryMin ? Number(form.salaryMin) : null,
        salaryMax: form.salaryMax ? Number(form.salaryMax) : null,
        experienceMin: Number(form.experienceMin),
        isRemote: form.isRemote,
        skills: form.skillsText.split(',').map((s) => s.trim()).filter(Boolean),
        description: form.description,
        responsibilities: form.responsibilities || null,
        requirements: form.requirements || null,
      };
      if (editingId) {
        await api.put(`/jobs/${editingId}`, payload);
        showToast('Job updated successfully', 'success');
      } else {
        await api.post('/jobs', payload);
        showToast('Job published successfully', 'success');
      }
      setModalOpen(false);
      await loadJobs();
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    } finally {
      setSaving(false);
    }
  };

  const toggleStatus = async (job: Job) => {
    const nextStatus = job.status === 'PUBLISHED' ? 'CLOSED' : 'PUBLISHED';
    try {
      await api.put(`/jobs/${job.id}`, { status: nextStatus });
      showToast(`Job ${nextStatus === 'PUBLISHED' ? 'published' : 'closed'}`, 'success');
      await loadJobs();
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.delete(`/jobs/${id}`);
      setJobs((prev) => prev.filter((j) => j.id !== id));
      showToast('Job deleted', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Job Management</h1>
          <p className="text-sm text-slate-500 mt-1">Create, edit, publish, or close your company's job postings.</p>
        </div>
        <button onClick={openCreate} className="btn-primary">
          <Plus className="h-4 w-4" /> Create Job Posting
        </button>
      </div>

      {loading ? (
        <div className="card h-48 animate-pulse bg-slate-100" />
      ) : jobs.length === 0 ? (
        <div className="card p-12 text-center">
          <p className="font-semibold text-slate-900">No job postings yet</p>
          <button onClick={openCreate} className="btn-primary mt-4">Post Your First Job</button>
        </div>
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
              <tr>
                <th className="px-5 py-3.5">Job Title</th>
                <th className="px-5 py-3.5">Type & Salary</th>
                <th className="px-5 py-3.5">Applicants</th>
                <th className="px-5 py-3.5">Status</th>
                <th className="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {jobs.map((job) => (
                <tr key={job.id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-4">
                    <p className="font-semibold text-slate-900">{job.title}</p>
                    <p className="text-xs text-slate-500">{job.location}</p>
                  </td>
                  <td className="px-5 py-4 text-xs text-slate-600">
                    <p>{formatLabel(job.employmentType)}</p>
                    <p className="font-medium text-slate-800">{formatSalary(job.salaryMin, job.salaryMax, job.currency)}</p>
                  </td>
                  <td className="px-5 py-4 font-semibold text-indigo-600">{job._count?.applications ?? 0}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ring-1 ring-inset ${statusBadgeClass(job.status)}`}>
                      {formatLabel(job.status)}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-right space-x-2 whitespace-nowrap">
                    <button onClick={() => toggleStatus(job)} className="text-xs font-semibold text-indigo-600 hover:underline">
                      {job.status === 'PUBLISHED' ? 'Close' : 'Publish'}
                    </button>
                    <button onClick={() => openEdit(job)} className="p-1.5 text-slate-500 hover:text-indigo-600" title="Edit">
                      <Edit2 className="h-4 w-4 inline" />
                    </button>
                    <button onClick={() => handleDelete(job.id)} className="p-1.5 text-slate-500 hover:text-rose-600" title="Delete">
                      <Trash2 className="h-4 w-4 inline" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6">
            <div className="flex items-center justify-between mb-5">
              <h2 className="text-lg font-bold text-slate-900">{editingId ? 'Edit Job Posting' : 'Create Job Posting'}</h2>
              <button onClick={() => setModalOpen(false)} className="text-slate-400 hover:text-slate-700">
                <X className="h-5 w-5" />
              </button>
            </div>

            <form onSubmit={handleSave} className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="sm:col-span-2">
                  <label className="label-text">Job Title *</label>
                  <input required className="input-field" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
                </div>
                <div>
                  <label className="label-text">Location *</label>
                  <input required className="input-field" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} />
                </div>
                <div>
                  <label className="label-text">Employment Type</label>
                  <select className="input-field" value={form.employmentType} onChange={(e) => setForm({ ...form, employmentType: e.target.value })}>
                    <option value="FULL_TIME">Full Time</option>
                    <option value="REMOTE">Remote</option>
                    <option value="CONTRACT">Contract</option>
                    <option value="PART_TIME">Part Time</option>
                    <option value="INTERNSHIP">Internship</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Min Salary (USD)</label>
                  <input type="number" className="input-field" value={form.salaryMin} onChange={(e) => setForm({ ...form, salaryMin: e.target.value })} />
                </div>
                <div>
                  <label className="label-text">Max Salary (USD)</label>
                  <input type="number" className="input-field" value={form.salaryMax} onChange={(e) => setForm({ ...form, salaryMax: e.target.value })} />
                </div>
                <div>
                  <label className="label-text">Min Experience (years)</label>
                  <input type="number" min={0} className="input-field" value={form.experienceMin} onChange={(e) => setForm({ ...form, experienceMin: Number(e.target.value) })} />
                </div>
                <div>
                  <label className="label-text">Status</label>
                  <select className="input-field" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
                    <option value="PUBLISHED">Published</option>
                    <option value="DRAFT">Draft</option>
                    <option value="CLOSED">Closed</option>
                  </select>
                </div>
                <div className="sm:col-span-2">
                  <label className="label-text">Required Skills (comma-separated)</label>
                  <input className="input-field" value={form.skillsText} onChange={(e) => setForm({ ...form, skillsText: e.target.value })} placeholder="React, TypeScript, Node.js, SQL" />
                </div>
                <div className="sm:col-span-2">
                  <label className="label-text">Description *</label>
                  <textarea required rows={3} minLength={20} className="input-field" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
                </div>
                <div className="sm:col-span-2">
                  <label className="label-text">Requirements</label>
                  <textarea rows={2} className="input-field" value={form.requirements} onChange={(e) => setForm({ ...form, requirements: e.target.value })} />
                </div>
              </div>

              <div className="flex justify-end gap-3 pt-3">
                <button type="button" onClick={() => setModalOpen(false)} className="btn-secondary">Cancel</button>
                <button type="submit" disabled={saving} className="btn-primary">
                  {saving && <Loader2 className="h-4 w-4 animate-spin" />}
                  {editingId ? 'Save Changes' : 'Publish Job'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
