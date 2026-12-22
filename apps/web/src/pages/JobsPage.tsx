import { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  MapPin,
  Briefcase,
  DollarSign,
  Bookmark,
  Sparkles,
  ChevronLeft,
  ChevronRight,
  SlidersHorizontal,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';
import { Job } from '../types';
import { formatLabel, formatSalary, matchScoreColor, timeAgo } from '../lib/utils';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';

export function JobsPage() {
  const { user } = useAuth();
  const { showToast } = useToast();

  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);

  const [search, setSearch] = useState('');
  const [location, setLocation] = useState('');
  const [employmentType, setEmploymentType] = useState('ALL');
  const [skill, setSkill] = useState('');
  const [salaryMin, setSalaryMin] = useState('');
  const [experienceMax, setExperienceMax] = useState('');
  const [sort, setSort] = useState('newest');

  const fetchJobs = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { page, limit: 8, sort };
      if (search.trim()) params.search = search.trim();
      if (location.trim()) params.location = location.trim();
      if (employmentType !== 'ALL') params.employmentType = employmentType;
      if (skill.trim()) params.skill = skill.trim();
      if (salaryMin) params.salaryMin = Number(salaryMin);
      if (experienceMax) params.experienceMax = Number(experienceMax);

      const res = await api.get('/jobs', { params });
      setJobs(res.data.data || []);
      setTotalPages(res.data.pagination?.totalPages || 1);
      setTotal(res.data.pagination?.total || 0);
    } catch (err) {
      showToast(getApiErrorMessage(err, 'Failed to load jobs'), 'error');
    } finally {
      setLoading(false);
    }
  }, [page, sort, search, location, employmentType, skill, salaryMin, experienceMax, showToast]);

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  const toggleSave = async (jobId: string) => {
    if (!user) {
      showToast('Please sign in as a candidate to save jobs', 'info');
      return;
    }
    try {
      const res = await api.post(`/jobs/${jobId}/save`);
      const saved = res.data.data.saved;
      setJobs((prev) => prev.map((j) => (j.id === jobId ? { ...j, isSaved: saved } : j)));
      showToast(saved ? 'Job saved to favorites' : 'Removed from saved jobs', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  const resetFilters = () => {
    setSearch('');
    setLocation('');
    setEmploymentType('ALL');
    setSkill('');
    setSalaryMin('');
    setExperienceMax('');
    setSort('newest');
    setPage(1);
  };

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-10">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-bold text-slate-900">Explore Open Positions</h1>
          <p className="text-sm text-slate-600 mt-1">
            {total} published {total === 1 ? 'role' : 'roles'} available
            {user?.role === 'CANDIDATE' && ' · Ranked with your profile match scores'}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-medium text-slate-500">Sort by:</span>
          <select
            value={sort}
            onChange={(e) => {
              setSort(e.target.value);
              setPage(1);
            }}
            className="input-field !w-auto !py-2"
          >
            <option value="newest">Newest</option>
            {user?.role === 'CANDIDATE' && <option value="relevance">Best Match</option>}
            <option value="views">Most Viewed</option>
          </select>
        </div>
      </div>

      {/* Filters */}
      <div className="card p-5 mb-8">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="relative">
            <Search className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Job title, company, or keyword..."
              className="input-field pl-9"
            />
          </div>

          <div className="relative">
            <MapPin className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              value={location}
              onChange={(e) => {
                setLocation(e.target.value);
                setPage(1);
              }}
              placeholder="Location (e.g. Remote, Austin)"
              className="input-field pl-9"
            />
          </div>

          <select
            value={employmentType}
            onChange={(e) => {
              setEmploymentType(e.target.value);
              setPage(1);
            }}
            className="input-field"
          >
            <option value="ALL">All Employment Types</option>
            <option value="FULL_TIME">Full Time</option>
            <option value="REMOTE">Remote</option>
            <option value="CONTRACT">Contract</option>
            <option value="PART_TIME">Part Time</option>
            <option value="INTERNSHIP">Internship</option>
          </select>

          <input
            type="text"
            value={skill}
            onChange={(e) => {
              setSkill(e.target.value);
              setPage(1);
            }}
            placeholder="Skill (e.g. React, Python)"
            className="input-field"
          />

          <input
            type="number"
            value={salaryMin}
            onChange={(e) => {
              setSalaryMin(e.target.value);
              setPage(1);
            }}
            placeholder="Min Salary (USD)"
            className="input-field"
          />

          <input
            type="number"
            value={experienceMax}
            onChange={(e) => {
              setExperienceMax(e.target.value);
              setPage(1);
            }}
            placeholder="Max Required Experience (yrs)"
            className="input-field"
          />

          <button
            onClick={resetFilters}
            className="btn-secondary lg:col-span-2"
          >
            <SlidersHorizontal className="h-4 w-4" />
            Reset Filters
          </button>
        </div>
      </div>

      {/* Results */}
      {loading ? (
        <div className="grid gap-4 md:grid-cols-2">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="card p-6 animate-pulse space-y-3">
              <div className="h-5 w-2/3 bg-slate-200 rounded" />
              <div className="h-4 w-1/3 bg-slate-200 rounded" />
              <div className="h-12 w-full bg-slate-100 rounded" />
            </div>
          ))}
        </div>
      ) : jobs.length === 0 ? (
        <div className="card p-12 text-center">
          <Briefcase className="h-10 w-10 text-slate-300 mx-auto mb-3" />
          <h3 className="text-lg font-semibold text-slate-900">No matching jobs found</h3>
          <p className="text-sm text-slate-500 mt-1">Try adjusting your search or clearing some filters.</p>
          <button onClick={resetFilters} className="btn-primary mt-5">
            Clear all filters
          </button>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {jobs.map((job) => (
            <div key={job.id} className="card p-6 hover:border-indigo-300 hover:shadow-md transition flex flex-col">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <Link
                    to={`/jobs/${job.id}`}
                    className="text-lg font-bold text-slate-900 hover:text-indigo-600 transition line-clamp-1"
                  >
                    {job.title}
                  </Link>
                  <p className="text-sm font-medium text-indigo-600 mt-0.5">{job.company?.name}</p>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  {typeof job.matchScore === 'number' && (
                    <span
                      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-bold ${matchScoreColor(
                        job.matchScore
                      )}`}
                    >
                      <Sparkles className="h-3 w-3" />
                      {job.matchScore}% Match
                    </span>
                  )}
                  {user?.role === 'CANDIDATE' && (
                    <button
                      onClick={() => toggleSave(job.id)}
                      className={`rounded-lg p-2 border transition ${
                        job.isSaved
                          ? 'bg-indigo-50 border-indigo-200 text-indigo-600'
                          : 'bg-white border-slate-200 text-slate-400 hover:text-indigo-600'
                      }`}
                      title={job.isSaved ? 'Remove from saved' : 'Save job'}
                    >
                      <Bookmark className={`h-4 w-4 ${job.isSaved ? 'fill-indigo-600' : ''}`} />
                    </button>
                  )}
                </div>
              </div>

              <div className="mt-3 flex flex-wrap gap-3 text-xs text-slate-600">
                <span className="inline-flex items-center gap-1">
                  <MapPin className="h-3.5 w-3.5 text-slate-400" />
                  {job.location}
                </span>
                <span className="inline-flex items-center gap-1">
                  <DollarSign className="h-3.5 w-3.5 text-slate-400" />
                  {formatSalary(job.salaryMin, job.salaryMax, job.currency)}
                </span>
                <span className="inline-flex items-center gap-1">
                  <Briefcase className="h-3.5 w-3.5 text-slate-400" />
                  {formatLabel(job.employmentType)}
                </span>
              </div>

              <p className="mt-3 text-sm text-slate-600 line-clamp-2 flex-1">{job.description}</p>

              <div className="mt-4 flex flex-wrap gap-1.5">
                {job.skills.slice(0, 5).map((s) => (
                  <span
                    key={s}
                    className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700"
                  >
                    {s}
                  </span>
                ))}
                {job.skills.length > 5 && (
                  <span className="text-xs text-slate-400 px-1 py-0.5">+{job.skills.length - 5} more</span>
                )}
              </div>

              <div className="mt-5 pt-4 border-t border-slate-100 flex items-center justify-between">
                <span className="text-xs text-slate-400">Posted {timeAgo(job.createdAt)}</span>
                <Link to={`/jobs/${job.id}`} className="text-sm font-semibold text-indigo-600 hover:underline">
                  View Details →
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="mt-8 flex items-center justify-center gap-3">
          <button
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
            className="btn-secondary !py-2"
          >
            <ChevronLeft className="h-4 w-4" /> Prev
          </button>
          <span className="text-sm font-medium text-slate-600">
            Page {page} of {totalPages}
          </span>
          <button
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
            className="btn-secondary !py-2"
          >
            Next <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      )}
    </div>
  );
}
