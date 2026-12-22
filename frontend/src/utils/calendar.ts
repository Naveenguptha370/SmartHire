import { Interview } from '../types';

function formatIcsDate(date: Date): string {
  return date.toISOString().replace(/[-:]/g, '').replace(/\.\d{3}Z$/, 'Z');
}

function escapeIcsText(text: string): string {
  return text.replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\n/g, '\\n');
}

export function downloadInterviewIcs(interview: Interview, titleFallback = 'SmartHire Interview'): void {
  const start = new Date(interview.scheduledAt);
  const end = new Date(start.getTime() + (interview.durationMins || 45) * 60000);
  const summary = interview.application?.job?.title
    ? `Interview: ${interview.application.job.title}`
    : titleFallback;
  const location =
    interview.type === 'ONLINE'
      ? interview.meetingLink || 'Online'
      : interview.location || 'On-site';
  const description = [
    `Interview Type: ${interview.type}`,
    interview.interviewer ? `Interviewer(s): ${interview.interviewer}` : '',
    interview.meetingLink ? `Meeting Link: ${interview.meetingLink}` : '',
  ]
    .filter(Boolean)
    .join('\n');

  const lines = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//SmartHire//Interview Scheduler//EN',
    'BEGIN:VEVENT',
    `UID:smarthire-${interview.id}@smarthire.dev`,
    `DTSTAMP:${formatIcsDate(new Date())}`,
    `DTSTART:${formatIcsDate(start)}`,
    `DTEND:${formatIcsDate(end)}`,
    `SUMMARY:${escapeIcsText(summary)}`,
    `LOCATION:${escapeIcsText(location)}`,
    `DESCRIPTION:${escapeIcsText(description)}`,
    'END:VEVENT',
    'END:VCALENDAR',
  ];

  const blob = new Blob([lines.join('\r\n')], { type: 'text/calendar;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `interview-${interview.id.slice(0, 8)}.ics`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
