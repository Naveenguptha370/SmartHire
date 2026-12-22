import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Bookmark, MapPin, DollarSign, Trash2 } from 'lucide-react';
import { api, getApiErrorMessage } from '../../lib/api';
import { Job } from '../../types';
import { formatSalary } from '../../lib/utils';
import { useToast } from '../../context/ToastContext';

export function SavedJobsPage() {
  const { showToast } = useToast();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/jobs/saved/list')
      .then((res) => setJobs(res.data.data || []))
      .finally(() => setLoading(false));
  }, []);

  const removeSaved = async (jobId: string) => {
    try {
      await api.post(`/jobs/${jobId}/save`);
      setJobs((prev) => prev.filter((j) => j.id !== jobId));
      showToast('Removed from saved jobs', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Saved Jobs</h1>
        <p className="text-sm text-slate-500 mt-1">Roles you bookmarked to review or apply to later.</p>
      </div>

      {loading ? (
        <div className="card h-40 animate-pulse bg-slate-100" />
      ) : jobs.length === 0 ? (
        <div className="card p-12 text-center">
          <Bookmark className="h-10 w-10 text-slate-300 mx-auto mb-3" />
          <h3 className="font-semibold text-slate-900">No saved jobs</h3>
          <p className="text-sm text-slate-500 mt-1">Bookmark roles from the job board to keep track of them here.</p>
          <Link to="/jobs" className="btn-primary mt-5">Explore Jobs</Link>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {jobs.map((job) => (
            <div key={job.id} className="card p-5 flex flex-col gap-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <Link to={`/jobs/${job.id}`} className="font-bold text-slate-900 hover:text-indigo-600">
                    {job.title}
                  </Link>
                  <p className="text-sm font-medium text-indigo-600">{job.company?.name}</p>
                </div>
                <button
                  onClick={() => removeSaved(job.id)}
                  className="p-2 rounded-lg text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                  title="Remove saved job"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
              <div className="flex flex-wrap gap-3 text-xs text-slate-600">
                <span className="inline-flex items-center gap-1"><MapPin className="h-3.5 w-3.5" /> {job.location}</span>
                <span className="inline-flex items-center gap-1"><DollarSign className="h-3.5 w-3.5" /> {formatSalary(job.salaryMin, job.salaryMax, job.currency)}</span>
              </div>
              <Link to={`/jobs/${job.id}`} className="text-xs font-semibold text-indigo-600 hover:underline mt-auto pt-2 border-t border-slate-100">
                View Details & Apply →
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
