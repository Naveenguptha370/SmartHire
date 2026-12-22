import { prisma } from '../database/prisma';

export async function createNotification(input: {
  userId: string;
  type:
    | 'APPLICATION_SUBMITTED'
    | 'STATUS_CHANGED'
    | 'INTERVIEW_SCHEDULED'
    | 'INTERVIEW_UPDATED'
    | 'JOB_RECOMMENDATION'
    | 'SYSTEM';
  title: string;
  message: string;
  link?: string;
}) {
  return prisma.notification.create({
    data: {
      userId: input.userId,
      type: input.type,
      title: input.title,
      message: input.message,
      link: input.link,
    },
  });
}
