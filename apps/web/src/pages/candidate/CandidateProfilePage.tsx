import { useState, useEffect } from 'react';
import { Loader2, Save } from 'lucide-react';
import { api, getApiErrorMessage } from '../../lib/api';
import { useToast } from '../../context/ToastContext';

export function CandidateProfilePage() {
  const { showToast } = useToast();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [completion, setCompletion] = useState(0);
  const [form, setForm] = useState({
    fullName: '',
    phone: '',
    headline: '',
    bio: '',
    location: '',
    yearsExperience: 0,
    currentTitle: '',
    expectedSalary: '',
    education: '',
    skillsText: '',
    linkedinUrl: '',
    githubUrl: '',
    portfolioUrl: '',
    openToWork: true,
  });

  useEffect(() => {
    api
      .get('/profile/candidate')
      .then((res) => {
        const u = res.data.data.user;
        const p = u?.candidateProfile;
        setCompletion(res.data.data.profileCompletion || 0);
        setForm({
          fullName: u?.fullName || '',
          phone: u?.phone || '',
          headline: p?.headline || '',
          bio: p?.bio || '',
          location: p?.location || '',
          yearsExperience: p?.yearsExperience ?? 0,
          currentTitle: p?.currentTitle || '',
          expectedSalary: p?.expectedSalary ? String(p.expectedSalary) : '',
          education: p?.education || '',
          skillsText: p?.skillsText || '',
          linkedinUrl: p?.linkedinUrl || '',
          githubUrl: p?.githubUrl || '',
          portfolioUrl: p?.portfolioUrl || '',
          openToWork: p?.openToWork ?? true,
        });
      })
      .finally(() => setLoading(false));
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await api.put('/profile/candidate', {
        ...form,
        yearsExperience: Number(form.yearsExperience),
        expectedSalary: form.expectedSalary ? Number(form.expectedSalary) : null,
      });
      setCompletion(res.data.data.profileCompletion || 0);
      showToast('Profile saved successfully!', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="card p-8 animate-pulse h-96 bg-slate-100" />;
  }

  return (
    <div className="max-w-3xl space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Candidate Profile</h1>
          <p className="text-sm text-slate-500 mt-1">Keep your profile updated for more accurate AI job recommendations.</p>
        </div>
        <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-bold text-indigo-700">
          {completion}% Complete
        </span>
      </div>

      <form onSubmit={handleSubmit} className="card p-6 space-y-5">
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="label-text">Full Name</label>
            <input
              className="input-field"
              value={form.fullName}
              onChange={(e) => setForm({ ...form, fullName: e.target.value })}
              required
            />
          </div>
          <div>
            <label className="label-text">Phone</label>
            <input
              className="input-field"
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
              placeholder="+1-555-0199"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="label-text">Professional Headline</label>
            <input
              className="input-field"
              value={form.headline}
              onChange={(e) => setForm({ ...form, headline: e.target.value })}
              placeholder="e.g. Full-Stack Engineer | React, TypeScript & Node.js"
            />
          </div>
          <div>
            <label className="label-text">Current Job Title</label>
            <input
              className="input-field"
              value={form.currentTitle}
              onChange={(e) => setForm({ ...form, currentTitle: e.target.value })}
            />
          </div>
          <div>
            <label className="label-text">Location</label>
            <input
              className="input-field"
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              placeholder="San Francisco, CA"
            />
          </div>
          <div>
            <label className="label-text">Years of Experience</label>
            <input
              type="number"
              min={0}
              max={50}
              className="input-field"
              value={form.yearsExperience}
              onChange={(e) => setForm({ ...form, yearsExperience: Number(e.target.value) })}
            />
          </div>
          <div>
            <label className="label-text">Expected Salary (USD/yr)</label>
            <input
              type="number"
              className="input-field"
              value={form.expectedSalary}
              onChange={(e) => setForm({ ...form, expectedSalary: e.target.value })}
              placeholder="120000"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="label-text">Education</label>
            <input
              className="input-field"
              value={form.education}
              onChange={(e) => setForm({ ...form, education: e.target.value })}
              placeholder="B.S. in Computer Science"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="label-text">Skills (comma-separated)</label>
            <input
              className="input-field"
              value={form.skillsText}
              onChange={(e) => setForm({ ...form, skillsText: e.target.value })}
              placeholder="TypeScript, React, Node.js, SQL, Docker, Git"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="label-text">Summary / Bio</label>
            <textarea
              rows={4}
              className="input-field"
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
            />
          </div>
          <div>
            <label className="label-text">LinkedIn URL</label>
            <input
              className="input-field"
              value={form.linkedinUrl}
              onChange={(e) => setForm({ ...form, linkedinUrl: e.target.value })}
            />
          </div>
          <div>
            <label className="label-text">GitHub URL</label>
            <input
              className="input-field"
              value={form.githubUrl}
              onChange={(e) => setForm({ ...form, githubUrl: e.target.value })}
            />
          </div>
        </div>

        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={form.openToWork}
            onChange={(e) => setForm({ ...form, openToWork: e.target.checked })}
            className="rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
          />
          Actively open to new opportunities
        </label>

        <div className="pt-2">
          <button type="submit" disabled={saving} className="btn-primary">
            {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
            Save Profile
          </button>
        </div>
      </form>
    </div>
  );
}
