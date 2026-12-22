import React, { useEffect, useState } from 'react';
import { Save } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, Card, Skeleton } from '../../components/ui';
import { candidateApi } from '../../api/candidate.api';
import { useToast } from '../../context/ToastContext';
import { getApiErrorMessage } from '../../utils/format';

export const CandidateProfilePage: React.FC = () => {
  const toast = useToast();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [completion, setCompletion] = useState(0);

  const [form, setForm] = useState({
    fullName: '',
    headline: '',
    bio: '',
    phone: '',
    location: '',
    experienceYears: 0,
    education: '',
    linkedinUrl: '',
    githubUrl: '',
    portfolioUrl: '',
    expectedSalary: '',
    availability: 'TWO_WEEKS',
    preferredType: 'FULL_TIME',
    skillsSummary: '',
  });

  useEffect(() => {
    candidateApi
      .getProfile()
      .then((res) => {
        const p = res.data.data.profile;
        setCompletion(p.completionPercentage ?? 0);
        setForm({
          fullName: p.user?.fullName || '',
          headline: p.headline || '',
          bio: p.bio || '',
          phone: p.phone || '',
          location: p.location || '',
          experienceYears: p.experienceYears ?? 0,
          education: p.education || '',
          linkedinUrl: p.linkedinUrl || '',
          githubUrl: p.githubUrl || '',
          portfolioUrl: p.portfolioUrl || '',
          expectedSalary: p.expectedSalary ? String(p.expectedSalary) : '',
          availability: p.availability || 'TWO_WEEKS',
          preferredType: p.preferredType || 'FULL_TIME',
          skillsSummary: p.skillsSummary || '',
        });
      })
      .finally(() => setLoading(false));
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await candidateApi.updateProfile({
        ...form,
        experienceYears: Number(form.experienceYears) || 0,
        expectedSalary: form.expectedSalary ? Number(form.expectedSalary) : null,
        availability: form.availability || null,
        preferredType: (form.preferredType as any) || null,
      });
      setCompletion(res.data.data.profile.completionPercentage ?? completion);
      toast.success('Profile saved successfully!');
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="My Profile">
        <Skeleton className="h-96 w-full rounded-2xl" />
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout title="My Profile">
      <Card className="p-6 max-w-4xl">
        <div className="flex items-center justify-between mb-6 pb-4 border-b border-slate-100">
          <div>
            <h2 className="text-lg font-bold text-slate-900">Candidate Profile</h2>
            <p className="text-xs text-slate-500">Keep your skills and experience updated for accurate job match scores.</p>
          </div>
          <span className="text-sm font-bold text-indigo-600 bg-indigo-50 px-3 py-1 rounded-full">
            {completion}% Complete
          </span>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Full Name</label>
              <input
                value={form.fullName}
                onChange={(e) => setForm({ ...form, fullName: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Headline</label>
              <input
                value={form.headline}
                onChange={(e) => setForm({ ...form, headline: e.target.value })}
                placeholder="e.g. Full-Stack TypeScript Engineer"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Professional Summary</label>
            <textarea
              rows={3}
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
            />
          </div>

          <div className="grid sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Phone</label>
              <input
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Location</label>
              <input
                value={form.location}
                onChange={(e) => setForm({ ...form, location: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Experience (Years)</label>
              <input
                type="number"
                min={0}
                max={50}
                value={form.experienceYears}
                onChange={(e) => setForm({ ...form, experienceYears: Number(e.target.value) })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Education</label>
              <input
                value={form.education}
                onChange={(e) => setForm({ ...form, education: e.target.value })}
                placeholder="B.S. in Computer Science"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Expected Salary (USD)</label>
              <input
                type="number"
                value={form.expectedSalary}
                onChange={(e) => setForm({ ...form, expectedSalary: e.target.value })}
                placeholder="120000"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Skills <span className="text-xs font-normal text-slate-400">(comma-separated)</span>
            </label>
            <input
              value={form.skillsSummary}
              onChange={(e) => setForm({ ...form, skillsSummary: e.target.value })}
              placeholder="React, TypeScript, Node.js, SQL, Docker"
              className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
            />
          </div>

          <div className="grid sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">LinkedIn URL</label>
              <input
                value={form.linkedinUrl}
                onChange={(e) => setForm({ ...form, linkedinUrl: e.target.value })}
                placeholder="https://linkedin.com/in/..."
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">GitHub URL</label>
              <input
                value={form.githubUrl}
                onChange={(e) => setForm({ ...form, githubUrl: e.target.value })}
                placeholder="https://github.com/..."
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Portfolio URL</label>
              <input
                value={form.portfolioUrl}
                onChange={(e) => setForm({ ...form, portfolioUrl: e.target.value })}
                placeholder="https://..."
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Availability</label>
              <select
                value={form.availability}
                onChange={(e) => setForm({ ...form, availability: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 bg-white focus:border-indigo-500 outline-none"
              >
                <option value="IMMEDIATE">Immediate</option>
                <option value="TWO_WEEKS">Two Weeks</option>
                <option value="ONE_MONTH">One Month</option>
                <option value="NOT_LOOKING">Not Actively Looking</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Preferred Employment Type</label>
              <select
                value={form.preferredType}
                onChange={(e) => setForm({ ...form, preferredType: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 bg-white focus:border-indigo-500 outline-none"
              >
                <option value="FULL_TIME">Full-Time</option>
                <option value="REMOTE">Remote</option>
                <option value="CONTRACT">Contract</option>
                <option value="PART_TIME">Part-Time</option>
                <option value="INTERNSHIP">Internship</option>
              </select>
            </div>
          </div>

          <div className="pt-2 flex justify-end">
            <Button type="submit" loading={saving} icon={<Save className="w-4 h-4" />}>
              Save Profile Changes
            </Button>
          </div>
        </form>
      </Card>
    </DashboardLayout>
  );
};
