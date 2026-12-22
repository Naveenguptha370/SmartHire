import { useState, useEffect, useRef } from 'react';
import { Upload, FileText, Trash2, Star, Sparkles, Loader2, CheckCircle2 } from 'lucide-react';
import { api, getApiErrorMessage } from '../../lib/api';
import { Job, MatchResult, Resume } from '../../types';
import { matchScoreColor, timeAgo } from '../../lib/utils';
import { useToast } from '../../context/ToastContext';

export function ResumeManagementPage() {
  const { showToast } = useToast();
  const fileRef = useRef<HTMLInputElement>(null);

  const [resumes, setResumes] = useState<Resume[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJobId, setSelectedJobId] = useState('');
  const [matchResult, setMatchResult] = useState<MatchResult | null>(null);
  const [title, setTitle] = useState('');
  const [uploading, setUploading] = useState(false);
  const [matching, setMatching] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      const [rRes, jRes] = await Promise.all([
        api.get('/resumes'),
        api.get('/jobs?limit=30'),
      ]);
      setResumes(rRes.data.data || []);
      const jobList: Job[] = jRes.data.data || [];
      setJobs(jobList);
      if (jobList.length > 0 && !selectedJobId) {
        setSelectedJobId(jobList[0].id);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    if (title.trim()) formData.append('title', title.trim());

    setUploading(true);
    try {
      await api.post('/resumes/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setTitle('');
      showToast('Resume uploaded and skills extracted!', 'success');
      await loadData();
    } catch (err) {
      showToast(getApiErrorMessage(err, 'Failed to upload resume'), 'error');
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  };

  const setPrimary = async (id: string) => {
    try {
      await api.patch(`/resumes/${id}/primary`);
      setResumes((prev) => prev.map((r) => ({ ...r, isPrimary: r.id === id })));
      showToast('Primary resume updated', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  const deleteResume = async (id: string) => {
    try {
      await api.delete(`/resumes/${id}`);
      setResumes((prev) => prev.filter((r) => r.id !== id));
      showToast('Resume deleted', 'success');
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    }
  };

  const runMatch = async () => {
    if (!selectedJobId) return;
    setMatching(true);
    try {
      const res = await api.post(`/resumes/match/${selectedJobId}`);
      setMatchResult(res.data.data);
    } catch (err) {
      showToast(getApiErrorMessage(err), 'error');
    } finally {
      setMatching(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Resume Management & AI Matching</h1>
        <p className="text-sm text-slate-500 mt-1">
          Upload PDF, DOCX, or TXT resumes to automatically extract skills and score compatibility against any open job.
        </p>
      </div>

      {/* Upload Box */}
      <div className="card p-6">
        <h2 className="text-base font-bold text-slate-900 mb-3">Upload a New Resume</h2>
        <div className="flex flex-col sm:flex-row gap-3">
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Resume title (e.g. Full-Stack 2026)"
            className="input-field sm:max-w-xs"
          />
          <input
            ref={fileRef}
            type="file"
            accept=".pdf,.docx,.txt"
            onChange={handleUpload}
            className="sr-only"
            id="resume-file-input"
          />
          <label
            htmlFor="resume-file-input"
            className="btn-primary cursor-pointer"
          >
            {uploading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
            {uploading ? 'Parsing Resume...' : 'Choose File & Upload'}
          </label>
        </div>
        <p className="text-xs text-slate-400 mt-2">Supported formats: PDF, DOCX, TXT · Max size: 5 MB</p>
      </div>

      {/* Resume List */}
      {loading ? (
        <div className="card h-40 animate-pulse bg-slate-100" />
      ) : resumes.length === 0 ? (
        <div className="card p-10 text-center">
          <FileText className="h-10 w-10 text-slate-300 mx-auto mb-3" />
          <p className="font-semibold text-slate-900">No resumes uploaded yet</p>
          <p className="text-sm text-slate-500 mt-1">Upload your first resume above to unlock automated skill extraction.</p>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {resumes.map((r) => (
            <div key={r.id} className="card p-5 space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <h3 className="font-bold text-slate-900 truncate">{r.title}</h3>
                    {r.isPrimary && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 px-2 py-0.5 text-[11px] font-semibold text-indigo-700">
                        <Star className="h-3 w-3 fill-indigo-600" /> Primary
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    {r.fileName} · {(r.fileSize / 1024).toFixed(0)} KB · Uploaded {timeAgo(r.createdAt)}
                  </p>
                </div>
                <button
                  onClick={() => deleteResume(r.id)}
                  className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                  title="Delete resume"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>

              {r.skills && r.skills.length > 0 && (
                <div>
                  <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wide mb-1.5">
                    Extracted Skills ({r.skills.length})
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {r.skills.map((s) => (
                      <span key={s.name} className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700">
                        {s.name}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {!r.isPrimary && (
                <button onClick={() => setPrimary(r.id)} className="btn-secondary !py-1.5 text-xs">
                  Set as Primary
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Interactive Match Tester */}
      <div className="card p-6 border-indigo-200 bg-gradient-to-br from-white to-indigo-50/40 space-y-4">
        <div className="flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-indigo-600" />
          <h2 className="text-lg font-bold text-slate-900">Run Compatibility Match</h2>
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <select
            value={selectedJobId}
            onChange={(e) => setSelectedJobId(e.target.value)}
            className="input-field flex-1"
          >
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                {j.title} — {j.company?.name}
              </option>
            ))}
          </select>
          <button onClick={runMatch} disabled={matching || !selectedJobId} className="btn-primary">
            {matching ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Analyze Match
          </button>
        </div>

        {matchResult && (
          <div className="rounded-xl bg-white border border-slate-200 p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm font-semibold text-slate-700">Compatibility Score</span>
              <span className={`rounded-full border px-3 py-1 text-sm font-bold ${matchScoreColor(matchResult.overallScore)}`}>
                {matchResult.overallScore}% Match
              </span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="text-lg font-bold text-indigo-600">{matchResult.skillScore}%</p>
                <p className="text-[11px] text-slate-500">Skills</p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="text-lg font-bold text-indigo-600">{matchResult.experienceScore}%</p>
                <p className="text-[11px] text-slate-500">Experience</p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="text-lg font-bold text-indigo-600">{matchResult.keywordScore}%</p>
                <p className="text-[11px] text-slate-500">Keywords</p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="text-lg font-bold text-indigo-600">{matchResult.requirementScore}%</p>
                <p className="text-[11px] text-slate-500">Requirements</p>
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 text-xs">
              <div>
                <p className="font-semibold text-emerald-700 mb-1.5 flex items-center gap-1">
                  <CheckCircle2 className="h-3.5 w-3.5" /> Matching Skills
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {matchResult.matchingSkills.map((s) => (
                    <span key={s} className="rounded bg-emerald-50 border border-emerald-200 px-2 py-0.5 text-emerald-800">{s}</span>
                  ))}
                </div>
              </div>
              <div>
                <p className="font-semibold text-amber-700 mb-1.5">Missing Skills</p>
                <div className="flex flex-wrap gap-1.5">
                  {matchResult.missingSkills.length > 0 ? (
                    matchResult.missingSkills.map((s) => (
                      <span key={s} className="rounded bg-amber-50 border border-amber-200 px-2 py-0.5 text-amber-800">{s}</span>
                    ))
                  ) : (
                    <span className="text-emerald-600 font-medium">None — great fit!</span>
                  )}
                </div>
              </div>
            </div>

            <div className="text-xs text-slate-600 border-t border-slate-100 pt-3">
              <p className="font-semibold text-slate-700 mb-1">Improvement Suggestions</p>
              <ul className="list-disc pl-4 space-y-1">
                {matchResult.suggestions.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
              <p className="text-[11px] text-slate-400 mt-2">{matchResult.explanation}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
