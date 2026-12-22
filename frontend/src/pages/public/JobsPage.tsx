import React, { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, SlidersHorizontal, Briefcase, ChevronLeft, ChevronRight } from 'lucide-react';
import { PublicLayout } from '../../components/layout/PublicLayout';
import { Button, Card, EmptyState, Skeleton } from '../../components/ui';
import { JobCard } from '../../components/shared/JobCard';
import { jobApi } from '../../api/job.api';
import { savedJobApi } from '../../api/services.api';
import { Job, PaginationMeta } from '../../types';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';

export const JobsPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const { user } = useAuth();
  const toast = useToast();

  const [jobs, setJobs] = useState<Job[]>([]);
  const [meta, setMeta] = useState<PaginationMeta>({ page: 1, limit: 9, total: 0, totalPages: 1 });
  const [loading, setLoading] = useState(true);
  const [savedIds, setSavedIds] = useState<Set<string>>(new Set());

  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [location, setLocation] = useState(searchParams.get('location') || '');
  const [employmentType, setEmploymentType] = useState(searchParams.get('employmentType') || '');
  const [skills, setSkills] = useState(searchParams.get('skills') || '');
  const [minSalary, setMinSalary] = useState(searchParams.get('minSalary') || '');
  const [sortBy, setSortBy] = useState<'newest' | 'relevance' | 'salary_desc'>(
    (searchParams.get('sortBy') as 'newest' | 'relevance' | 'salary_desc') || 'newest'
  );
  const [page, setPage] = useState(Number(searchParams.get('page')) || 1);
  const [popularSkills, setPopularSkills] = useState<{ id: string; name: string; count: number }[]>([]);

  useEffect(() => {
    jobApi
      .listSkills()
      .then((res) => {
        const sorted = res.data.data.skills
          .map((s) => ({ id: s.id, name: s.name, count: s._count?.jobSkills ?? 0 }))
          .filter((s) => s.count > 0)
          .sort((a, b) => b.count - a.count)
          .slice(0, 10);
        setPopularSkills(sorted);
      })
      .catch(() => {});
  }, []);

  const fetchJobs = useCallback(async () => {
    setLoading(true);
    try {
      const res = await jobApi.listPublic({
        search: search || undefined,
        location: location || undefined,
        employmentType: employmentType || undefined,
        skills: skills || undefined,
        minSalary: minSalary ? Number(minSalary) : undefined,
        sortBy,
        page,
        limit: 9,
      });
      setJobs(res.data.data.jobs);
      setMeta(res.data.meta);
    } catch {
      toast.error('Failed to load jobs.');
    } finally {
      setLoading(false);
    }
  }, [search, location, employmentType, skills, minSalary, sortBy, page, toast]);

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  useEffect(() => {
    if (user?.role === 'CANDIDATE') {
      savedJobApi
        .list()
        .then((res) => setSavedIds(new Set(res.data.data.savedJobs.map((s) => s.jobId))))
        .catch(() => {});
    }
  }, [user]);

  const handleApplyFilters = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    const params: Record<string, string> = {};
    if (search) params.search = search;
    if (location) params.location = location;
    if (employmentType) params.employmentType = employmentType;
    if (skills) params.skills = skills;
    if (minSalary) params.minSalary = minSalary;
    if (sortBy !== 'newest') params.sortBy = sortBy;
    setSearchParams(params);
  };

  const handleClear = () => {
    setSearch('');
    setLocation('');
    setEmploymentType('');
    setSkills('');
    setMinSalary('');
    setSortBy('newest');
    setPage(1);
    setSearchParams({});
  };

  const handleToggleSave = async (jobId: string) => {
    if (!user) {
      toast.info('Please sign in as a candidate to save jobs.');
      return;
    }
    try {
      if (savedIds.has(jobId)) {
        await savedJobApi.remove(jobId);
        setSavedIds((prev) => {
          const next = new Set(prev);
          next.delete(jobId);
          return next;
        });
        toast.info('Removed from saved jobs');
      } else {
        await savedJobApi.save(jobId);
        setSavedIds((prev) => new Set(prev).add(jobId));
        toast.success('Job saved!');
      }
    } catch {
      toast.error('Could not update saved job');
    }
  };

  return (
    <PublicLayout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-8">
          <h1 className="text-3xl font-extrabold text-slate-900">Explore open positions</h1>
          <p className="mt-1 text-slate-600 text-sm">
            {meta.total} {meta.total === 1 ? 'role' : 'roles'} currently open across verified companies.
          </p>
        </div>

        <Card className="p-5 mb-8">
          <form onSubmit={handleApplyFilters} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-3">
            <div className="lg:col-span-2 relative">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Job title, keyword, company..."
                className="w-full pl-9 pr-3 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
              />
            </div>

            <input
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="Location (e.g. Remote)"
              className="px-3 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
            />

            <select
              value={employmentType}
              onChange={(e) => setEmploymentType(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none bg-white"
            >
              <option value="">All Types</option>
              <option value="FULL_TIME">Full-Time</option>
              <option value="REMOTE">Remote</option>
              <option value="CONTRACT">Contract</option>
              <option value="PART_TIME">Part-Time</option>
              <option value="INTERNSHIP">Internship</option>
            </select>

            <input
              value={skills}
              onChange={(e) => setSkills(e.target.value)}
              placeholder="Skills (e.g. React, SQL)"
              className="px-3 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
            />

            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as 'newest' | 'relevance' | 'salary_desc')}
              className="px-3 py-2 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none bg-white"
            >
              <option value="newest">Sort: Newest</option>
              <option value="relevance">Sort: Most Viewed</option>
              <option value="salary_desc">Sort: Highest Salary</option>
            </select>

            <div className="lg:col-span-6 flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100">
              <div className="flex items-center gap-2 text-xs text-slate-600">
                <SlidersHorizontal className="w-4 h-4 text-slate-400" />
                <span>Min Salary ($):</span>
                <input
                  type="number"
                  value={minSalary}
                  onChange={(e) => setMinSalary(e.target.value)}
                  placeholder="e.g. 100000"
                  className="w-32 px-2.5 py-1.5 text-xs rounded-lg border border-slate-300 focus:border-indigo-500 outline-none"
                />
              </div>
              <div className="flex items-center gap-2">
                <Button type="button" variant="ghost" size="sm" onClick={handleClear}>
                  Reset
                </Button>
                <Button type="submit" size="sm">
                  Apply Filters
                </Button>
              </div>
            </div>
          </form>
          {popularSkills.length > 0 && (
            <div className="mt-4 pt-3 border-t border-slate-100 flex flex-wrap items-center gap-2">
              <span className="text-xs font-medium text-slate-500">Popular skills:</span>
              {popularSkills.map((skill) => {
                const active = skills.toLowerCase().split(',').map((s) => s.trim()).includes(skill.name.toLowerCase());
                return (
                  <button
                    key={skill.id}
                    type="button"
                    onClick={() => {
                      setSkills(active ? '' : skill.name);
                      setPage(1);
                    }}
                    className={`px-2.5 py-1 rounded-full text-xs font-medium border transition-colors ${
                      active
                        ? 'bg-indigo-600 text-white border-indigo-600'
                        : 'bg-slate-50 text-slate-700 border-slate-200 hover:border-indigo-300 hover:text-indigo-700'
                    }`}
                  >
                    {skill.name} ({skill.count})
                  </button>
                );
              })}
            </div>
          )}
        </Card>

        {loading ? (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[1, 2, 3, 4, 5, 6].map((i) => (
              <Card key={i} className="p-5 space-y-4">
                <Skeleton className="h-6 w-2/3" />
                <Skeleton className="h-4 w-1/3" />
                <Skeleton className="h-12 w-full" />
              </Card>
            ))}
          </div>
        ) : jobs.length === 0 ? (
          <EmptyState
            icon={<Briefcase className="w-6 h-6" />}
            title="No matching jobs found"
            description="Try adjusting your search keywords, location, or filters to explore more opportunities."
            action={
              <Button variant="outline" onClick={handleClear}>
                Clear all filters
              </Button>
            }
          />
        ) : (
          <>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {jobs.map((job) => (
                <JobCard
                  key={job.id}
                  job={job}
                  isSaved={savedIds.has(job.id)}
                  onToggleSave={user?.role === 'CANDIDATE' ? handleToggleSave : undefined}
                />
              ))}
            </div>

            {meta.totalPages > 1 && (
              <div className="mt-10 flex items-center justify-center gap-3">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                  icon={<ChevronLeft className="w-4 h-4" />}
                >
                  Previous
                </Button>
                <span className="text-sm text-slate-600 font-medium">
                  Page {meta.page} of {meta.totalPages}
                </span>
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page >= meta.totalPages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next <ChevronRight className="w-4 h-4 ml-1" />
                </Button>
              </div>
            )}
          </>
        )}
      </div>
    </PublicLayout>
  );
};
