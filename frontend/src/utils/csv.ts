import { Application } from '../types';

function escapeCsvCell(value: unknown): string {
  const str = String(value ?? '').replace(/"/g, '""');
  return `"${str}"`;
}

export function exportApplicantsToCsv(applications: Application[], filename = 'smarthire-applicants.csv'): void {
  const headers = ['Candidate Name', 'Email', 'Job Title', 'Status', 'Match Score (%)', 'Applied Date'];
  const rows = applications.map((app) => [
    app.candidate?.user?.fullName || '',
    app.candidate?.user?.email || '',
    app.job.title,
    app.status,
    app.matchScore ?? '',
    new Date(app.appliedAt).toISOString().split('T')[0],
  ]);

  const csvContent = [
    headers.map(escapeCsvCell).join(','),
    ...rows.map((row) => row.map(escapeCsvCell).join(',')),
  ].join('\n');

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
