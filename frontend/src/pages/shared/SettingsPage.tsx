import React, { useState } from 'react';
import { Lock, Building2, Save } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, Card } from '../../components/ui';
import { useAuth } from '../../context/AuthContext';
import { authApi } from '../../api/auth.api';
import { recruiterApi } from '../../api/recruiter.api';
import { useToast } from '../../context/ToastContext';
import { getApiErrorMessage } from '../../utils/format';

export const SettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const toast = useToast();

  const [pwForm, setPwForm] = useState({ currentPassword: '', newPassword: '' });
  const [savingPw, setSavingPw] = useState(false);

  const [companyForm, setCompanyForm] = useState({
    name: user?.recruiterProfile?.company?.name || '',
    industry: user?.recruiterProfile?.company?.industry || '',
    location: user?.recruiterProfile?.company?.location || '',
    website: user?.recruiterProfile?.company?.website || '',
    description: user?.recruiterProfile?.company?.description || '',
  });
  const [savingCompany, setSavingCompany] = useState(false);

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingPw(true);
    try {
      await authApi.changePassword(pwForm);
      toast.success('Password updated successfully!');
      setPwForm({ currentPassword: '', newPassword: '' });
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSavingPw(false);
    }
  };

  const handleCompanySave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingCompany(true);
    try {
      await recruiterApi.updateCompany(companyForm);
      await refreshUser();
      toast.success('Company profile updated!');
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSavingCompany(false);
    }
  };

  return (
    <DashboardLayout title="Settings">
      <div className="max-w-3xl space-y-6">
        {user?.role === 'RECRUITER' && (
          <Card className="p-6">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2 mb-4">
              <Building2 className="w-4 h-4 text-indigo-600" /> Company Profile
            </h2>
            <form onSubmit={handleCompanySave} className="space-y-4">
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Company Name</label>
                  <input
                    required
                    value={companyForm.name}
                    onChange={(e) => setCompanyForm({ ...companyForm, name: e.target.value })}
                    className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Industry</label>
                  <input
                    required
                    value={companyForm.industry}
                    onChange={(e) => setCompanyForm({ ...companyForm, industry: e.target.value })}
                    className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Location</label>
                  <input
                    required
                    value={companyForm.location}
                    onChange={(e) => setCompanyForm({ ...companyForm, location: e.target.value })}
                    className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Website</label>
                  <input
                    value={companyForm.website}
                    onChange={(e) => setCompanyForm({ ...companyForm, website: e.target.value })}
                    placeholder="https://..."
                    className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
                <textarea
                  rows={3}
                  value={companyForm.description}
                  onChange={(e) => setCompanyForm({ ...companyForm, description: e.target.value })}
                  className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
                />
              </div>
              <Button type="submit" loading={savingCompany} icon={<Save className="w-4 h-4" />}>
                Save Company
              </Button>
            </form>
          </Card>
        )}

        <Card className="p-6">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2 mb-4">
            <Lock className="w-4 h-4 text-indigo-600" /> Change Password
          </h2>
          <form onSubmit={handlePasswordChange} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Current Password</label>
              <input
                required
                type="password"
                value={pwForm.currentPassword}
                onChange={(e) => setPwForm({ ...pwForm, currentPassword: e.target.value })}
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                New Password <span className="text-xs font-normal text-slate-400">(8+ chars, letter & number)</span>
              </label>
              <input
                required
                type="password"
                value={pwForm.newPassword}
                onChange={(e) => setPwForm({ ...pwForm, newPassword: e.target.value })}
                className="w-full px-3.5 py-2 text-sm rounded-xl border border-slate-300 outline-none"
              />
            </div>
            <Button type="submit" loading={savingPw}>
              Update Password
            </Button>
          </form>
        </Card>
      </div>
    </DashboardLayout>
  );
};
