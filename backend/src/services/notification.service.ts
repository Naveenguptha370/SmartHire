import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';

export async function createNotification(input: {
  userId: string;
  type: 'APPLICATION' | 'STATUS_CHANGE' | 'INTERVIEW' | 'RECOMMENDATION' | 'SYSTEM';
  title: string;
  message: string;
  link?: string;
}) {
  return prisma.notification.create({ data: input });
}

export async function getUserNotifications(userId: string, limit = 30) {
  const [notifications, unreadCount] = await Promise.all([
    prisma.notification.findMany({
      where: { userId },
      orderBy: { createdAt: 'desc' },
      take: limit,
    }),
    prisma.notification.count({ where: { userId, isRead: false } }),
  ]);

  return { notifications, unreadCount };
}

export async function markNotificationRead(userId: string, notificationId: string) {
  const existing = await prisma.notification.findUnique({ where: { id: notificationId } });
  if (!existing || existing.userId !== userId) {
    throw ApiError.notFound('Notification not found');
  }
  return prisma.notification.update({
    where: { id: notificationId },
    data: { isRead: true },
  });
}

export async function markAllNotificationsRead(userId: string) {
  await prisma.notification.updateMany({
    where: { userId, isRead: false },
    data: { isRead: true },
  });
  return { message: 'All notifications marked as read' };
}
