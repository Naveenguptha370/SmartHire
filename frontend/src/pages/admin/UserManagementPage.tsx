import React, { useCallback, useEffect, useState } from 'react';
import { Search } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Badge, Button, Card, Skeleton } from '../../components/ui';
import { adminApi } from '../../api/services.api';
import { User } from '../../types';
import { useToast } from '../../context/ToastContext';
import { formatDate, getApiErrorMessage } from '../../utils/format';

export const UserManagementPage: React.FC = () => {
  const toast = useToast();
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [role, setRole] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const res = await adminApi.listUsers({
        search: search || undefined,
        role: role || undefined,
      });
      setUsers(res.data.data.users);
    } finally {
      setLoading(false);
    }
  }, [search, role]);

  useEffect(() => {
    load();
  }, [load]);

  const handleToggleSuspend = async (u: User) => {
    try {
      await adminApi.updateUser(u.id, { isSuspended: !u.isSuspended });
      toast.success(u.isSuspended ? 'User reactivated' : 'User suspended');
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  return (
    <DashboardLayout title="User Management">
      <Card className="p-4 mb-6 flex flex-wrap gap-3 items-center">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by name or email..."
            className="w-full pl-9 pr-3 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
          />
        </div>
        <select
          value={role}
          onChange={(e) => setRole(e.target.value)}
          className="px-3 py-2 text-sm rounded-xl border border-slate-300 bg-white outline-none"
        >
          <option value="">All Roles</option>
          <option value="CANDIDATE">Candidates</option>
          <option value="RECRUITER">Recruiters</option>
          <option value="ADMIN">Admins</option>
        </select>
      </Card>

      {loading ? (
        <Skeleton className="h-72 rounded-2xl" />
      ) : (
        <Card className="p-6 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-slate-500 uppercase border-b border-slate-200">
                <th className="pb-3 font-semibold">User</th>
                <th className="pb-3 font-semibold">Role</th>
                <th className="pb-3 font-semibold">Status</th>
                <th className="pb-3 font-semibold">Joined</th>
                <th className="pb-3 font-semibold text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-slate-50">
                  <td className="py-3">
                    <p className="font-semibold text-slate-900">{u.fullName}</p>
                    <p className="text-xs text-slate-500">{u.email}</p>
                  </td>
                  <td className="py-3">
                    <Badge variant={u.role === 'ADMIN' ? 'rose' : u.role === 'RECRUITER' ? 'indigo' : 'sky'}>
                      {u.role}
                    </Badge>
                  </td>
                  <td className="py-3">
                    <Badge variant={u.isSuspended ? 'rose' : 'emerald'}>
                      {u.isSuspended ? 'Suspended' : 'Active'}
                    </Badge>
                  </td>
                  <td className="py-3 text-xs text-slate-500">{formatDate(u.createdAt)}</td>
                  <td className="py-3 text-right">
                    {u.role !== 'ADMIN' && (
                      <Button
                        size="sm"
                        variant={u.isSuspended ? 'outline' : 'ghost'}
                        className={u.isSuspended ? '' : 'text-rose-600 hover:bg-rose-50'}
                        onClick={() => handleToggleSuspend(u)}
                      >
                        {u.isSuspended ? 'Reactivate' : 'Suspend'}
                      </Button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </DashboardLayout>
  );
};
