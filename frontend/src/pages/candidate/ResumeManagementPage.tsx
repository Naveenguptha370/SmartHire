import React, { useEffect, useRef, useState } from 'react';
import { Upload, FileText, Trash2, Star, Sparkles } from 'lucide-react';
import { DashboardLayout } from '../../components/layout/DashboardLayout';
import { Badge, Button, Card, EmptyState, Skeleton } from '../../components/ui';
import { resumeApi } from '../../api/resume.api';
import { Resume } from '../../types';
import { useToast } from '../../context/ToastContext';
import { formatDate, formatFileSize, getApiErrorMessage } from '../../utils/format';

export const ResumeManagementPage: React.FC = () => {
  const toast = useToast();
  const fileRef = useRef<HTMLInputElement>(null);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await resumeApi.listMine();
      setResumes(res.data.data.resumes);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      await resumeApi.upload(file);
      toast.success('Resume uploaded and parsed successfully!');
      await load();
    } catch (err) {
      toast.error(getApiErrorMessage(err, 'Failed to upload resume'));
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  };

  const handleSetPrimary = async (id: string) => {
    try {
      await resumeApi.setPrimary(id);
      toast.success('Primary resume updated');
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await resumeApi.remove(id);
      toast.info('Resume deleted');
      load();
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    }
  };

  return (
    <DashboardLayout title="Resume Management">
      <Card className="p-8 mb-6 text-center border-dashed border-2 border-indigo-200 bg-indigo-50/30">
        <div className="w-12 h-12 rounded-2xl bg-indigo-100 text-indigo-600 flex items-center justify-center mx-auto mb-3">
          <Upload className="w-6 h-6" />
        </div>
        <h2 className="text-base font-bold text-slate-900">Upload a Resume (PDF, DOCX, or TXT)</h2>
        <p className="mt-1 text-xs text-slate-600 max-w-md mx-auto">
          SmartHire automatically extracts text and detects technical, domain, and soft skills to compute transparent job match scores. Max size: 5MB.
        </p>
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={handleUpload}
          className="hidden"
          id="resume-upload-input"
        />
        <div className="mt-4">
          <Button
            loading={uploading}
            onClick={() => fileRef.current?.click()}
            icon={<Upload className="w-4 h-4" />}
          >
            Choose Resume File
          </Button>
        </div>
      </Card>

      {loading ? (
        <Skeleton className="h-48 w-full rounded-2xl" />
      ) : resumes.length === 0 ? (
        <EmptyState
          icon={<FileText className="w-6 h-6" />}
          title="No resumes uploaded"
          description="Upload your first resume above to unlock automated skill extraction and job recommendations."
        />
      ) : (
        <div className="space-y-4">
          {resumes.map((resume) => (
            <Card key={resume.id} className="p-6">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div className="flex items-start gap-3.5 min-w-0">
                  <div className="w-11 h-11 rounded-xl bg-slate-900 text-white flex items-center justify-center shrink-0">
                    <FileText className="w-5 h-5" />
                  </div>
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-sm font-bold text-slate-900 truncate">{resume.originalName}</h3>
                      {resume.isPrimary && <Badge variant="emerald">Primary Resume</Badge>}
                    </div>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {formatFileSize(resume.fileSize)} · Uploaded {formatDate(resume.uploadedAt)}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {!resume.isPrimary && (
                    <Button
                      size="sm"
                      variant="outline"
                      icon={<Star className="w-3.5 h-3.5" />}
                      onClick={() => handleSetPrimary(resume.id)}
                    >
                      Set Primary
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="ghost"
                    className="text-rose-600 hover:bg-rose-50"
                    icon={<Trash2 className="w-3.5 h-3.5" />}
                    onClick={() => handleDelete(resume.id)}
                  >
                    Delete
                  </Button>
                </div>
              </div>

              <div className="mt-4 pt-4 border-t border-slate-100">
                <p className="text-xs font-semibold text-slate-700 flex items-center gap-1.5 mb-2">
                  <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
                  Extracted Skills ({resume.skills.length})
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {resume.skills.length === 0 ? (
                    <span className="text-xs text-slate-400">No catalog skills detected in extracted text.</span>
                  ) : (
                    resume.skills.map((rs) => (
                      <Badge key={rs.id} variant="indigo">
                        {rs.skill.name}
                      </Badge>
                    ))
                  )}
                </div>
              </div>

              <details className="mt-4">
                <summary className="text-xs font-semibold text-slate-600 cursor-pointer hover:text-indigo-600">
                  Preview extracted resume text
                </summary>
                <pre className="mt-2 p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 whitespace-pre-wrap max-h-48 overflow-y-auto font-sans">
                  {resume.extractedText}
                </pre>
              </details>
            </Card>
          ))}
        </div>
      )}
    </DashboardLayout>
  );
};
