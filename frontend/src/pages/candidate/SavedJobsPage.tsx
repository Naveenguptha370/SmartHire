import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bookmark } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Button, EmptyState, Skeleton } from '../../components/ui';
import { JobCard } from '../../components/shared/JobCard';
import { savedJobApi } from '../../api/services.api';
import { SavedJob } from '../../types';
import { useToast } from '../../context/ToastContext';

export const SavedJobsPage: React.FC = () => {
  const toast = useToast();
  const [items, setItems] = useState<SavedJob[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const res = await savedJobApi.list();
      setItems(res.data.data.savedJobs);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleUnsave = async (jobId: string) => {
    await savedJobApi.remove(jobId);
    setItems((prev) => prev.filter((s) => s.jobId !== jobId));
    toast.info('Removed from saved jobs');
  };

  return (
    <DashboardLayout title="Saved Jobs">
      {loading ? (
        <Skeleton className="h-48 w-full rounded-2xl" />
      ) : items.length === 0 ? (
        <EmptyState
          icon={<Bookmark className="w-6 h-6" />}
          title="No saved jobs"
          description="Bookmark roles you're interested in so you can easily review and apply later."
          action={
            <Link to="/jobs">
              <Button>Browse Jobs</Button>
            </Link>
          }
        />
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {items.map((s) => (
            <JobCard key={s.id} job={s.job} isSaved onToggleSave={handleUnsave} />
          ))}
        </div>
      )}
    </DashboardLayout>
  );
};
