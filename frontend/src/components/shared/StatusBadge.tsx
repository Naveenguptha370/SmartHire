import React from 'react';
import { Badge } from '../ui';
import { formatLabel } from '../../utils/format';

export const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const map: Record<string, 'indigo' | 'emerald' | 'amber' | 'rose' | 'slate' | 'sky'> = {
    APPLIED: 'sky',
    UNDER_REVIEW: 'amber',
    SHORTLISTED: 'indigo',
    INTERVIEW_SCHEDULED: 'indigo',
    HIRED: 'emerald',
    REJECTED: 'rose',
    WITHDRAWN: 'slate',
    PUBLISHED: 'emerald',
    DRAFT: 'slate',
    CLOSED: 'rose',
    FLAGGED: 'amber',
    SCHEDULED: 'indigo',
    RESCHEDULED: 'amber',
    COMPLETED: 'emerald',
    CANCELLED: 'rose',
  };

  return <Badge variant={map[status] || 'slate'}>{formatLabel(status)}</Badge>;
};

export const MatchScoreBadge: React.FC<{ score: number; size?: 'sm' | 'lg' }> = ({ score, size = 'sm' }) => {
  const tone =
    score >= 80
      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
      : score >= 60
      ? 'bg-indigo-50 text-indigo-700 border-indigo-200'
      : 'bg-amber-50 text-amber-700 border-amber-200';

  if (size === 'lg') {
    const strokeColor = score >= 80 ? '#10b981' : score >= 60 ? '#4f46e5' : '#f59e0b';
    const radius = 32;
    const circumference = 2 * Math.PI * radius;
    const offset = circumference - (Math.min(100, Math.max(0, score)) / 100) * circumference;

    return (
      <div className="relative inline-flex items-center justify-center w-20 h-20">
        <svg className="w-20 h-20 -rotate-90" viewBox="0 0 80 80">
          <circle cx="40" cy="40" r={radius} stroke="#e2e8f0" strokeWidth="7" fill="none" />
          <circle
            cx="40"
            cy="40"
            r={radius}
            stroke={strokeColor}
            strokeWidth="7"
            fill="none"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
          />
        </svg>
        <span className="absolute text-lg font-bold text-slate-900">{score}%</span>
      </div>
    );
  }

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${tone}`}>
      {score}% match
    </span>
  );
};
