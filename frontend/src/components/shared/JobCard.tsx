import React from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Briefcase, DollarSign, Clock, Bookmark } from 'lucide-react';
import { Job, MatchResult } from '../../types';
import { Badge, Card } from '../ui';
import { formatLabel, formatRelativeTime, formatSalaryRange } from '../../utils/format';
import { MatchScoreBadge } from './StatusBadge';

export const JobCard: React.FC<{
  job: Job;
  match?: MatchResult;
  isSaved?: boolean;
  onToggleSave?: (jobId: string) => void;
}> = ({ job, match, isSaved, onToggleSave }) => {
  return (
    <Card className="p-5 hover:border-indigo-300 hover:shadow-md transition-all flex flex-col gap-4">
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-3.5 min-w-0">
          <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-indigo-600 to-slate-900 text-white font-bold text-base flex items-center justify-center shrink-0">
            {job.company?.name?.slice(0, 2).toUpperCase() || 'SH'}
          </div>
          <div className="min-w-0">
            <Link
              to={`/jobs/${job.id}`}
              className="text-base font-semibold text-slate-900 hover:text-indigo-600 transition-colors line-clamp-1"
            >
              {job.title}
            </Link>
            <p className="text-sm text-slate-600 font-medium">{job.company?.name}</p>
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {match && <MatchScoreBadge score={match.overallScore} />}
          {onToggleSave && (
            <button
              onClick={() => onToggleSave(job.id)}
              className={`p-2 rounded-lg border transition-colors ${
                isSaved
                  ? 'bg-indigo-50 border-indigo-200 text-indigo-600'
                  : 'bg-white border-slate-200 text-slate-400 hover:text-indigo-600 hover:border-indigo-200'
              }`}
              title={isSaved ? 'Remove from saved' : 'Save job'}
              aria-label={isSaved ? 'Remove from saved' : 'Save job'}
            >
              <Bookmark className={`w-4 h-4 ${isSaved ? 'fill-current' : ''}`} />
            </button>
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-xs text-slate-600">
        <span className="inline-flex items-center gap-1">
          <MapPin className="w-3.5 h-3.5 text-slate-400" />
          {job.location}
        </span>
        <span className="inline-flex items-center gap-1">
          <Briefcase className="w-3.5 h-3.5 text-slate-400" />
          {formatLabel(job.employmentType)}
        </span>
        <span className="inline-flex items-center gap-1">
          <DollarSign className="w-3.5 h-3.5 text-slate-400" />
          {formatSalaryRange(job.salaryMin, job.salaryMax, job.currency)}
        </span>
        <span className="inline-flex items-center gap-1">
          <Clock className="w-3.5 h-3.5 text-slate-400" />
          {formatRelativeTime(job.createdAt)}
        </span>
      </div>

      <p className="text-sm text-slate-600 line-clamp-2">{job.description}</p>

      <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100">
        <div className="flex flex-wrap gap-1.5">
          {job.skills.slice(0, 4).map((js) => (
            <Badge key={js.id} variant="indigo">
              {js.skill.name}
            </Badge>
          ))}
          {job.skills.length > 4 && <Badge variant="slate">+{job.skills.length - 4}</Badge>}
        </div>
        <Link
          to={`/jobs/${job.id}`}
          className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 whitespace-nowrap"
        >
          View Details →
        </Link>
      </div>
    </Card>
  );
};
