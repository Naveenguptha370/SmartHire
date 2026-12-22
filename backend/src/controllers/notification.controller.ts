import { Request, Response, NextFunction } from 'express';
import * as notificationService from '../services/notification.service';
import { sendSuccess } from '../utils/apiResponse';

export async function list(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await notificationService.getUserNotifications(req.user!.id);
    sendSuccess(res, result);
  } catch (err) {
    next(err);
  }
}

export async function markRead(req: Request, res: Response, next: NextFunction) {
  try {
    const notification = await notificationService.markNotificationRead(req.user!.id, String(req.params.id));
    sendSuccess(res, { notification });
  } catch (err) {
    next(err);
  }
}

export async function markAllRead(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await notificationService.markAllNotificationsRead(req.user!.id);
    sendSuccess(res, result);
  } catch (err) {
    next(err);
  }
}
