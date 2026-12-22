export function formatSalary(min?: number | null, max?: number | null, currency = 'USD'): string {
  if (!min && !max) return 'Competitive';
  const fmt = (n: number) =>
    new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency,
      maximumFractionDigits: 0,
    }).format(n);
  if (min && max) return `${fmt(min)} – ${fmt(max)}`;
  if (min) return `From ${fmt(min)}`;
  return `Up to ${fmt(max!)}`;
}

export function formatLabel(value: string): string {
  return value
    .toLowerCase()
    .split('_')
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(' ');
}

export function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'Just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(dateStr).toLocaleDateString();
}

export function statusBadgeClass(status: string): string {
  switch (status) {
    case 'PUBLISHED':
    case 'HIRED':
    case 'COMPLETED':
      return 'bg-emerald-50 text-emerald-700 ring-emerald-600/20';
    case 'SHORTLISTED':
    case 'INTERVIEW_SCHEDULED':
    case 'SCHEDULED':
      return 'bg-indigo-50 text-indigo-700 ring-indigo-600/20';
    case 'UNDER_REVIEW':
    case 'APPLIED':
    case 'RESCHEDULED':
      return 'bg-amber-50 text-amber-700 ring-amber-600/20';
    case 'REJECTED':
    case 'CANCELLED':
    case 'CLOSED':
      return 'bg-rose-50 text-rose-700 ring-rose-600/20';
    default:
      return 'bg-slate-100 text-slate-700 ring-slate-500/20';
  }
}

export function matchScoreColor(score: number): string {
  if (score >= 80) return 'text-emerald-700 bg-emerald-50 border-emerald-200';
  if (score >= 60) return 'text-indigo-700 bg-indigo-50 border-indigo-200';
  if (score >= 40) return 'text-amber-700 bg-amber-50 border-amber-200';
  return 'text-slate-700 bg-slate-100 border-slate-200';
}
