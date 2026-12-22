import { Request, Response, NextFunction } from 'express';
import * as adminService from '../services/admin.service';
import { sendSuccess } from '../utils/apiResponse';

export async function getAnalytics(_req: Request, res: Response, next: NextFunction) {
  try {
    const analytics = await adminService.getAdminAnalytics();
    sendSuccess(res, analytics);
  } catch (err) {
    next(err);
  }
}

export async function listUsers(req: Request, res: Response, next: NextFunction) {
  try {
    const role = typeof req.query.role === 'string' ? req.query.role : undefined;
    const search = typeof req.query.search === 'string' ? req.query.search : undefined;
    const users = await adminService.listUsers(role, search);
    sendSuccess(res, { users });
  } catch (err) {
    next(err);
  }
}

export async function updateUser(req: Request, res: Response, next: NextFunction) {
  try {
    const user = await adminService.updateUserStatus(req.user!.id, String(req.params.id), req.body);
    sendSuccess(res, { user }, 200, 'User updated successfully');
  } catch (err) {
    next(err);
  }
}

export async function listJobs(_req: Request, res: Response, next: NextFunction) {
  try {
    const jobs = await adminService.listAllJobsForAdmin();
    sendSuccess(res, { jobs });
  } catch (err) {
    next(err);
  }
}

export async function moderateJob(req: Request, res: Response, next: NextFunction) {
  try {
    const job = await adminService.moderateJob(
      req.user!.id,
      String(req.params.id),
      req.body.status,
      req.body.reason
    );
    sendSuccess(res, { job }, 200, 'Job moderation status updated');
  } catch (err) {
    next(err);
  }
}

export async function listApplications(_req: Request, res: Response, next: NextFunction) {
  try {
    const applications = await adminService.listAllApplicationsForAdmin();
    sendSuccess(res, { applications });
  } catch (err) {
    next(err);
  }
}

export async function listAuditLogs(req: Request, res: Response, next: NextFunction) {
  try {
    const entityType = typeof req.query.entityType === 'string' ? req.query.entityType : undefined;
    const limit = typeof req.query.limit === 'string' ? parseInt(req.query.limit, 10) || 50 : 50;
    const auditLogs = await adminService.listAuditLogs(entityType, limit);
    sendSuccess(res, { auditLogs });
  } catch (err) {
    next(err);
  }
}
