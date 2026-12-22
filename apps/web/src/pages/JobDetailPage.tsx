import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import {
  MapPin,
  DollarSign,
  Briefcase,
  Building2,
  Bookmark,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  ArrowLeft,
  Loader2,
  Clock,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';
import { Job, Resume } from '../types';
import { formatLabel, formatSalary, matchScoreColor, timeAgo } from '../lib/utils';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';

export function JobDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [job, setJob] = useState<Job | null>(null);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedResumeId, setSelectedResumeId] = useState('');
  const [coverLetter, setCoverLetter] = useState('');
  const [loading, setLoading] = useState(true);
  const [applying, setApplying] = useState(false);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const res = await api.get(`/jobs/${id}`);
        setJob(res.data.data);
        if (user?.role === 'CANDIDATE') {
          const rRes = await api.get('/resumes');
          const list: Resume[] = rRes.data.data || [];
          setResumes(list);
          const primary = list.find((r) => r.isPrimary) || list[0];
          if (primary) setSelectedResumeId(primary.id);
        }
      } catch (err) {
        showToast(getApiErrorMessage(err, 'Failed to load job details'), 'error');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id, user, showToast]);

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) {
      navigate('/login');
      return;
    }
    setApplying(true);
    try {
      await api.post(`/applications/jobs/${id}/apply`, {
        resumeId: selectedResumeId || null,
        coverLetter: coverLetter.trim() || null,
      });
      setJob((prev) => (prev ? { ...prev, hasApplied: true } : prev));
      showToast('Application submitted successfully!', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err, 'Failed to apply'), 'error');
    } finally {
      setApplying(false);
    }
  };

  const toggleSave = async () => {
    if (!user) {
      navigate('/login');
      return;
    }
    try {
      const res = await api.post(`/jobs/${id}/save`);
      setJob((prev) => (prev ? { ...prev, isSaved: res.data.data.saved } : prev));
      showToast(res.data.data.saved ? 'Job saved' : 'Removed from saved jobs', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-12">
        <div className="card p-10 animate-pulse space-y-4">
          <div className="h-8 w-1/2 bg-slate-200 rounded" />
          <div className="h-4 w-1/4 bg-slate-200 rounded" />
          <div className="h-40 w-full bg-slate-100 rounded" />
        </div>
      </div>
    );
  }

  if (!job) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-16 text-center">
        <h2 className="text-2xl font-bold text-slate-900">Job not found</h2>
        <Link to="/jobs" className="btn-primary mt-5">
          Back to Job Board
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 py-10">
      <Link to="/jobs" className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-indigo-600 mb-6">
        <ArrowLeft className="h-4 w-4" />
        Back to Jobs
      </Link>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Main content */}
        <div className="lg:col-span-2 space-y-6">
          <div className="card p-6 sm:p-8">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <h1 className="text-2xl sm:text-3xl font-bold text-slate-900">{job.title}</h1>
                <div className="flex items-center gap-2 mt-2 text-indigo-600 font-semibold">
                  <Building2 className="h-4 w-4" />
                  <span>{job.company?.name}</span>
                </div>
              </div>

              {user?.role === 'CANDIDATE' && (
                <button onClick={toggleSave} className="btn-secondary">
                  <Bookmark className={`h-4 w-4 ${job.isSaved ? 'fill-indigo-600 text-indigo-600' : ''}`} />
                  {job.isSaved ? 'Saved' : 'Save Job'}
                </button>
              )}
            </div>

            <div className="mt-5 flex flex-wrap gap-4 text-sm text-slate-600">
              <span className="inline-flex items-center gap-1.5">
                <MapPin className="h-4 w-4 text-slate-400" />
                {job.location}
              </span>
              <span className="inline-flex items-center gap-1.5">
                <DollarSign className="h-4 w-4 text-slate-400" />
                {formatSalary(job.salaryMin, job.salaryMax, job.currency)}
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Briefcase className="h-4 w-4 text-slate-400" />
                {formatLabel(job.employmentType)} · {job.experienceMin}+ yrs exp
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Clock className="h-4 w-4 text-slate-400" />
                Posted {timeAgo(job.createdAt)}
              </span>
            </div>

            <div className="mt-6 flex flex-wrap gap-2">
              {job.skills.map((s) => (
                <span key={s} className="rounded-lg bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                  {s}
                </span>
              ))}
            </div>

            <div className="mt-8 space-y-6 text-sm text-slate-700 leading-relaxed">
              <div>
                <h2 className="text-base font-bold text-slate-900 mb-2">Role Overview</h2>
                <p className="whitespace-pre-line">{job.description}</p>
              </div>
              {job.responsibilities && (
                <div>
                  <h2 className="text-base font-bold text-slate-900 mb-2">Responsibilities</h2>
                  <p className="whitespace-pre-line">{job.responsibilities}</p>
                </div>
              )}
              {job.requirements && (
                <div>
                  <h2 className="text-base font-bold text-slate-900 mb-2">Requirements</h2>
                  <p className="whitespace-pre-line">{job.requirements}</p>
                </div>
              )}
            </div>
          </div>

          {/* Transparent AI Match Breakdown */}
          {job.match && (
            <div className="card p-6 border-indigo-200 bg-gradient-to-br from-white to-indigo-50/40">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                <div className="flex items-center gap-2">
                  <Sparkles className="h-5 w-5 text-indigo-600" />
                  <h2 className="text-lg font-bold text-slate-900">Compatibility Breakdown</h2>
                </div>
                <span className={`rounded-full border px-3 py-1 text-sm font-bold ${matchScoreColor(job.match.overallScore)}`}>
                  {job.match.overallScore}% Overall Match
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-5">
                {[
                  { label: 'Skills (55%)', value: job.match.skillScore },
                  { label: 'Experience (20%)', value: job.match.experienceScore },
                  { label: 'Keywords (15%)', value: job.match.keywordScore },
                  { label: 'Requirements (10%)', value: job.match.requirementScore },
                ].map((m) => (
                  <div key={m.label} className="rounded-lg bg-white border border-slate-200 p-3 text-center">
                    <p className="text-xl font-bold text-indigo-600">{m.value}%</p>
                    <p className="text-[11px] font-medium text-slate-500 mt-0.5">{m.label}</p>
                  </div>
                ))}
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <p className="text-xs font-semibold text-emerald-700 flex items-center gap-1 mb-2">
                    <CheckCircle2 className="h-3.5 w-3.5" /> Matching Skills ({job.match.matchingSkills.length})
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {job.match.matchingSkills.length > 0 ? (
                      job.match.matchingSkills.map((s) => (
                        <span key={s} className="rounded-md bg-emerald-50 border border-emerald-200 px-2 py-0.5 text-xs text-emerald-800">
                          {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-slate-500">No direct matches detected yet</span>
                    )}
                  </div>
                </div>
                <div>
                  <p className="text-xs font-semibold text-amber-700 flex items-center gap-1 mb-2">
                    <AlertTriangle className="h-3.5 w-3.5" /> Missing Skills ({job.match.missingSkills.length})
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {job.match.missingSkills.length > 0 ? (
                      job.match.missingSkills.map((s) => (
                        <span key={s} className="rounded-md bg-amber-50 border border-amber-200 px-2 py-0.5 text-xs text-amber-800">
                          {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-emerald-600 font-medium">All required skills matched!</span>
                    )}
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-4 border-t border-indigo-100">
                <p className="text-xs font-semibold text-slate-700 mb-1">Suggestions</p>
                <ul className="list-disc pl-4 text-xs text-slate-600 space-y-1">
                  {job.match.suggestions.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
                <p className="text-[11px] text-slate-400 mt-3">
                  Engine: <code>{job.match.provider}</code> (deterministic local scoring fallback — no external AI API key required)
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Apply sidebar */}
        <div className="space-y-6">
          <div className="card p-6 sticky top-24">
            <h2 className="text-lg font-bold text-slate-900 mb-4">Apply for this role</h2>

            {job.hasApplied ? (
              <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 text-center">
                <CheckCircle2 className="h-8 w-8 text-emerald-600 mx-auto mb-2" />
                <p className="font-semibold text-emerald-900 text-sm">You've already applied!</p>
                <Link to="/candidate/applications" className="text-xs font-semibold text-emerald-700 underline mt-2 inline-block">
                  Track application status
                </Link>
              </div>
            ) : user?.role === 'RECRUITER' || user?.role === 'ADMIN' ? (
              <p className="text-sm text-slate-500">
                You are signed in as a {user.role.toLowerCase()}. Switch to a candidate account to submit applications.
              </p>
            ) : !user ? (
              <div className="space-y-3">
                <p className="text-sm text-slate-600">Sign in or create a candidate account to apply and view your personalized match score.</p>
                <Link to="/login" className="btn-primary w-full">Sign in to Apply</Link>
                <Link to="/register" className="btn-secondary w-full">Create Account</Link>
              </div>
            ) : (
              <form onSubmit={handleApply} className="space-y-4">
                <div>
                  <label className="label-text">Select Resume</label>
                  {resumes.length > 0 ? (
                    <select
                      value={selectedResumeId}
                      onChange={(e) => setSelectedResumeId(e.target.value)}
                      className="input-field"
                    >
                      {resumes.map((r) => (
                        <option key={r.id} value={r.id}>
                          {r.title} {r.isPrimary ? '(Primary)' : ''}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <div className="rounded-lg bg-amber-50 border border-amber-200 p-3 text-xs text-amber-800">
                      No resume uploaded yet.{' '}
                      <Link to="/candidate/resumes" className="font-semibold underline">
                        Upload a resume
                      </Link>{' '}
                      for higher match accuracy.
                    </div>
                  )}
                </div>

                <div>
                  <label className="label-text">Cover Letter (optional)</label>
                  <textarea
                    rows={4}
                    value={coverLetter}
                    onChange={(e) => setCoverLetter(e.target.value)}
                    placeholder="Briefly highlight why you're a great fit..."
                    className="input-field"
                  />
                </div>

                <button type="submit" disabled={applying} className="btn-primary w-full">
                  {applying && <Loader2 className="h-4 w-4 animate-spin" />}
                  Submit Application
                </button>
              </form>
            )}
          </div>

          {job.company?.description && (
            <div className="card p-6">
              <h3 className="text-sm font-bold text-slate-900 mb-2">About {job.company.name}</h3>
              <p className="text-xs text-slate-600 leading-relaxed">{job.company.description}</p>
              {job.company.industry && (
                <p className="text-xs text-slate-500 mt-3">
                  Industry: <span className="font-medium text-slate-700">{job.company.industry}</span>
                </p>
              )}
              {job.company.size && (
                <p className="text-xs text-slate-500 mt-1">
                  Size: <span className="font-medium text-slate-700">{job.company.size} employees</span>
                </p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
