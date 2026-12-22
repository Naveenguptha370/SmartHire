import React, { useEffect, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import {
  MapPin,
  Briefcase,
  DollarSign,
  Calendar,
  ArrowLeft,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  Bookmark,
  Send,
  Building2,
  Share2,
} from 'lucide-react';
import { PublicLayout } from '../../components/layout/PublicLayout';
import { Badge, Button, Card, Modal, Skeleton } from '../../components/ui';
import { MatchScoreBadge } from '../../components/shared/StatusBadge';
import { jobApi } from '../../api/job.api';
import { applicationApi, matchingApi, savedJobApi } from '../../api/services.api';
import { resumeApi } from '../../api/resume.api';
import { Job, MatchResult, Resume } from '../../types';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { formatDate, formatLabel, formatSalaryRange, getApiErrorMessage } from '../../utils/format';

export const JobDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  const [job, setJob] = useState<Job | null>(null);
  const [match, setMatch] = useState<MatchResult | null>(null);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [loading, setLoading] = useState(true);
  const [isSaved, setIsSaved] = useState(false);

  const [applyOpen, setApplyOpen] = useState(false);
  const [selectedResumeId, setSelectedResumeId] = useState('');
  const [coverLetter, setCoverLetter] = useState('');
  const [applying, setApplying] = useState(false);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    jobApi
      .getById(id)
      .then((res) => setJob(res.data.data.job))
      .catch(() => toast.error('Job not found'))
      .finally(() => setLoading(false));
  }, [id, toast]);

  useEffect(() => {
    if (!id || user?.role !== 'CANDIDATE') return;
    matchingApi
      .matchJob(id)
      .then((res) => setMatch(res.data.data.match))
      .catch(() => {});
    resumeApi
      .listMine()
      .then((res) => {
        const list = res.data.data.resumes;
        setResumes(list);
        const primary = list.find((r) => r.isPrimary) || list[0];
        if (primary) setSelectedResumeId(primary.id);
      })
      .catch(() => {});
    savedJobApi
      .list()
      .then((res) => setIsSaved(res.data.data.savedJobs.some((s) => s.jobId === id)))
      .catch(() => {});
  }, [id, user]);

  const handleToggleSave = async () => {
    if (!user || !id) {
      navigate('/login');
      return;
    }
    try {
      if (isSaved) {
        await savedJobApi.remove(id);
        setIsSaved(false);
        toast.info('Removed from saved jobs');
      } else {
        await savedJobApi.save(id);
        setIsSaved(true);
        toast.success('Job saved!');
      }
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    setApplying(true);
    try {
      await applicationApi.apply({
        jobId: id,
        resumeId: selectedResumeId || undefined,
        coverLetter: coverLetter || undefined,
      });
      toast.success('Application submitted successfully!');
      setApplyOpen(false);
      navigate('/candidate/applications');
    } catch (err) {
      toast.error(getApiErrorMessage(err, 'Failed to submit application'));
    } finally {
      setApplying(false);
    }
  };

  if (loading) {
    return (
      <PublicLayout>
        <div className="max-w-6xl mx-auto px-4 py-10 space-y-6">
          <Skeleton className="h-10 w-1/2" />
          <Skeleton className="h-48 w-full" />
        </div>
      </PublicLayout>
    );
  }

  if (!job) {
    return (
      <PublicLayout>
        <div className="max-w-3xl mx-auto px-4 py-20 text-center">
          <h2 className="text-2xl font-bold text-slate-900">Job not found</h2>
          <Link to="/jobs" className="inline-block mt-4">
            <Button>Back to Jobs</Button>
          </Link>
        </div>
      </PublicLayout>
    );
  }

  return (
    <PublicLayout>
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link
          to="/jobs"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-indigo-600 mb-6"
        >
          <ArrowLeft className="w-4 h-4" /> Back to jobs
        </Link>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left main column */}
          <div className="lg:col-span-2 space-y-6">
            <Card className="p-6 sm:p-8">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div className="flex items-start gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-indigo-600 to-slate-900 text-white font-bold text-xl flex items-center justify-center shrink-0">
                    {job.company?.name?.slice(0, 2).toUpperCase()}
                  </div>
                  <div>
                    <h1 className="text-2xl font-extrabold text-slate-900">{job.title}</h1>
                    <p className="text-base font-semibold text-indigo-600">{job.company?.name}</p>
                    <div className="mt-3 flex flex-wrap gap-x-4 gap-y-2 text-sm text-slate-600">
                      <span className="inline-flex items-center gap-1.5">
                        <MapPin className="w-4 h-4 text-slate-400" /> {job.location}
                      </span>
                      <span className="inline-flex items-center gap-1.5">
                        <Briefcase className="w-4 h-4 text-slate-400" /> {formatLabel(job.employmentType)}
                      </span>
                      <span className="inline-flex items-center gap-1.5">
                        <DollarSign className="w-4 h-4 text-slate-400" />
                        {formatSalaryRange(job.salaryMin, job.salaryMax, job.currency)}
                      </span>
                      <span className="inline-flex items-center gap-1.5">
                        <Calendar className="w-4 h-4 text-slate-400" />
                        {job.experienceMin}
                        {job.experienceMax ? `–${job.experienceMax}` : '+'} yrs exp
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-6 pt-6 border-t border-slate-100 flex flex-wrap gap-3">
                {user?.role === 'CANDIDATE' ? (
                  <>
                    <Button size="lg" icon={<Send className="w-4 h-4" />} onClick={() => setApplyOpen(true)}>
                      Apply Now
                    </Button>
                    <Button
                      size="lg"
                      variant="outline"
                      icon={<Bookmark className={`w-4 h-4 ${isSaved ? 'fill-current text-indigo-600' : ''}`} />}
                      onClick={handleToggleSave}
                    >
                      {isSaved ? 'Saved' : 'Save Job'}
                    </Button>
                  </>
                ) : !user ? (
                  <Link to="/login">
                    <Button size="lg" icon={<Send className="w-4 h-4" />}>
                      Sign in to Apply
                    </Button>
                  </Link>
                ) : null}
                <Button
                  size="lg"
                  variant="ghost"
                  icon={<Share2 className="w-4 h-4" />}
                  onClick={async () => {
                    try {
                      await navigator.clipboard.writeText(window.location.href);
                      toast.success('Job link copied to clipboard!');
                    } catch {
                      toast.info('Copy the URL from your browser address bar.');
                    }
                  }}
                >
                  Share
                </Button>
              </div>
            </Card>

            <Card className="p-6 sm:p-8 space-y-6">
              <div>
                <h2 className="text-lg font-bold text-slate-900 mb-2">Job Description</h2>
                <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">{job.description}</p>
              </div>
              {job.requirements && (
                <div>
                  <h2 className="text-lg font-bold text-slate-900 mb-2">Requirements</h2>
                  <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">{job.requirements}</p>
                </div>
              )}
              {job.responsibilities && (
                <div>
                  <h2 className="text-lg font-bold text-slate-900 mb-2">Responsibilities</h2>
                  <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">{job.responsibilities}</p>
                </div>
              )}
              <div>
                <h2 className="text-lg font-bold text-slate-900 mb-3">Required Skills</h2>
                <div className="flex flex-wrap gap-2">
                  {job.skills.map((js) => (
                    <Badge key={js.id} variant="indigo">
                      {js.skill.name}
                    </Badge>
                  ))}
                </div>
              </div>
            </Card>
          </div>

          {/* Right sidebar */}
          <div className="space-y-6">
            {match && (
              <Card className="p-6 border-indigo-200 bg-gradient-to-b from-indigo-50/60 to-white">
                <div className="flex items-center gap-2 text-indigo-700 font-bold text-sm mb-4">
                  <Sparkles className="w-4 h-4" /> AI Match Analysis
                </div>

                <div className="flex items-center gap-4 mb-5">
                  <MatchScoreBadge score={match.overallScore} size="lg" />
                  <div className="space-y-1 text-xs text-slate-600 flex-1">
                    <div className="flex justify-between">
                      <span>Skills</span>
                      <span className="font-bold text-slate-900">{match.skillScore}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Experience</span>
                      <span className="font-bold text-slate-900">{match.experienceScore}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Keywords</span>
                      <span className="font-bold text-slate-900">{match.keywordScore}%</span>
                    </div>
                  </div>
                </div>

                {match.matchingSkills.length > 0 && (
                  <div className="mb-4">
                    <p className="text-xs font-semibold text-emerald-700 flex items-center gap-1 mb-1.5">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Matching Skills
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {match.matchingSkills.map((s) => (
                        <Badge key={s} variant="emerald">
                          {s}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {match.missingSkills.length > 0 && (
                  <div className="mb-4">
                    <p className="text-xs font-semibold text-amber-700 flex items-center gap-1 mb-1.5">
                      <AlertTriangle className="w-3.5 h-3.5" /> Missing Skills
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {match.missingSkills.map((s) => (
                        <Badge key={s} variant="amber">
                          {s}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {match.suggestions.length > 0 && (
                  <div className="pt-3 border-t border-slate-200/70">
                    <p className="text-xs font-semibold text-slate-700 mb-1.5">Improvement Suggestions</p>
                    <ul className="space-y-1 text-xs text-slate-600 list-disc pl-4">
                      {match.suggestions.map((s, idx) => (
                        <li key={idx}>{s}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <p className="mt-4 text-[11px] text-slate-400">{match.providerNote}</p>
              </Card>
            )}

            <Card className="p-6 space-y-4">
              <div className="flex items-center gap-2 font-bold text-slate-900">
                <Building2 className="w-4 h-4 text-indigo-600" /> About {job.company?.name}
              </div>
              <p className="text-sm text-slate-600 leading-relaxed">
                {job.company?.description || 'Verified SmartHire employer.'}
              </p>
              <dl className="text-xs space-y-2 pt-3 border-t border-slate-100">
                <div className="flex justify-between">
                  <dt className="text-slate-500">Industry</dt>
                  <dd className="font-semibold text-slate-800">{job.company?.industry}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-slate-500">Location</dt>
                  <dd className="font-semibold text-slate-800">{job.company?.location}</dd>
                </div>
                {job.applicationDeadline && (
                  <div className="flex justify-between">
                    <dt className="text-slate-500">Deadline</dt>
                    <dd className="font-semibold text-slate-800">{formatDate(job.applicationDeadline)}</dd>
                  </div>
                )}
              </dl>
            </Card>
          </div>
        </div>
      </div>

      <Modal open={applyOpen} onClose={() => setApplyOpen(false)} title={`Apply for ${job.title}`}>
        <form onSubmit={handleApply} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Select Resume</label>
            {resumes.length === 0 ? (
              <p className="text-xs text-amber-700 bg-amber-50 border border-amber-200 p-3 rounded-xl">
                No resume uploaded yet. You can still apply, or{' '}
                <Link to="/candidate/resumes" className="underline font-semibold">
                  upload a resume first
                </Link>{' '}
                for higher match accuracy.
              </p>
            ) : (
              <select
                value={selectedResumeId}
                onChange={(e) => setSelectedResumeId(e.target.value)}
                className="w-full px-3 py-2.5 text-sm rounded-xl border border-slate-300 bg-white focus:border-indigo-500 outline-none"
              >
                {resumes.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.originalName} {r.isPrimary ? '(Primary)' : ''}
                  </option>
                ))}
              </select>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Cover Letter (Optional)</label>
            <textarea
              rows={5}
              value={coverLetter}
              onChange={(e) => setCoverLetter(e.target.value)}
              placeholder="Explain why you're a great fit for this role..."
              className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:border-indigo-500 outline-none"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="outline" onClick={() => setApplyOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={applying}>
              Submit Application
            </Button>
          </div>
        </form>
      </Modal>
    </PublicLayout>
  );
};
