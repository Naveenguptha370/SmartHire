import { useState, useEffect } from 'react';
import { Save, Loader2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { api, getApiErrorMessage } from '../lib/api';

export function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const { showToast } = useToast();
  const [saving, setSaving] = useState(false);

  const [companyForm, setCompanyForm] = useState({
    name: '',
    industry: '',
    size: '',
    location: '',
    website: '',
    description: '',
  });

  useEffect(() => {
    if (user?.role === 'RECRUITER') {
      api.get('/companies/mine').then((res) => {
        const c = res.data.data;
        if (c) {
          setCompanyForm({
            name: c.name || '',
            industry: c.industry || '',
            size: c.size || '',
            location: c.location || '',
            website: c.website || '',
            description: c.description || '',
          });
        }
      });
    }
  }, [user]);

  const saveCompany = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.post('/companies/mine', companyForm);
      await refreshUser();
      showToast('Company settings updated', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Account Settings</h1>
        <p className="text-sm text-slate-500 mt-1">Manage your account and workspace preferences.</p>
      </div>

      <div className="card p-6 space-y-3 text-sm">
        <h2 className="text-base font-bold text-slate-900">Account Details</h2>
        <div className="grid sm:grid-cols-2 gap-3 pt-1">
          <div>
            <p className="text-xs text-slate-500">Full Name</p>
            <p className="font-semibold text-slate-900">{user?.fullName}</p>
          </div>
          <div>
            <p className="text-xs text-slate-500">Email</p>
            <p className="font-semibold text-slate-900">{user?.email}</p>
          </div>
          <div>
            <p className="text-xs text-slate-500">Role</p>
            <p className="font-semibold text-indigo-600">{user?.role}</p>
          </div>
          <div>
            <p className="text-xs text-slate-500">AI Matching Engine</p>
            <p className="font-semibold text-slate-900">local-deterministic-v1</p>
          </div>
        </div>
      </div>

      {user?.role === 'RECRUITER' && (
        <form onSubmit={saveCompany} className="card p-6 space-y-4">
          <h2 className="text-base font-bold text-slate-900">Company Profile</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <label className="label-text">Company Name *</label>
              <input
                required
                className="input-field"
                value={companyForm.name}
                onChange={(e) => setCompanyForm({ ...companyForm, name: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Industry</label>
              <input
                className="input-field"
                value={companyForm.industry}
                onChange={(e) => setCompanyForm({ ...companyForm, industry: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Company Size</label>
              <input
                className="input-field"
                placeholder="50-200"
                value={companyForm.size}
                onChange={(e) => setCompanyForm({ ...companyForm, size: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Headquarters Location</label>
              <input
                className="input-field"
                value={companyForm.location}
                onChange={(e) => setCompanyForm({ ...companyForm, location: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Website</label>
              <input
                className="input-field"
                placeholder="https://..."
                value={companyForm.website}
                onChange={(e) => setCompanyForm({ ...companyForm, website: e.target.value })}
              />
            </div>
            <div className="sm:col-span-2">
              <label className="label-text">About Company</label>
              <textarea
                rows={3}
                className="input-field"
                value={companyForm.description}
                onChange={(e) => setCompanyForm({ ...companyForm, description: e.target.value })}
              />
            </div>
          </div>
          <button type="submit" disabled={saving} className="btn-primary">
            {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
            Save Company Profile
          </button>
        </form>
      )}
    </div>
  );
}
