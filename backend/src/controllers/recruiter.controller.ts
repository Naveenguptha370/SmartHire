import { Request, Response, NextFunction } from 'express';
import * as recruiterService from '../services/recruiter.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function getProfile(req: Request, res: Response, next: NextFunction) {
  try {
    const profile = await recruiterService.getRecruiterProfile(req.user!.id);
    sendSuccess(res, { profile });
  } catch (err) {
    next(err);
  }
}

export async function updateProfile(req: Request, res: Response, next: NextFunction) {
  try {
    const profile = await recruiterService.updateRecruiterProfile(req.user!.id, req.body);
    sendSuccess(res, { profile }, 200, 'Recruiter profile updated successfully');
  } catch (err) {
    next(err);
  }
}

export async function getDashboard(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.recruiterProfileId) {
      throw ApiError.badRequest('Recruiter profile not found');
    }
    const dashboard = await recruiterService.getRecruiterDashboardStats(req.user.recruiterProfileId);
    sendSuccess(res, dashboard);
  } catch (err) {
    next(err);
  }
}
