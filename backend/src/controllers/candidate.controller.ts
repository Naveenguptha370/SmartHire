import { Request, Response, NextFunction } from 'express';
import * as candidateService from '../services/candidate.service';
import { sendSuccess } from '../utils/apiResponse';

export async function getProfile(req: Request, res: Response, next: NextFunction) {
  try {
    const profile = await candidateService.getCandidateProfile(req.user!.id);
    sendSuccess(res, { profile });
  } catch (err) {
    next(err);
  }
}

export async function updateProfile(req: Request, res: Response, next: NextFunction) {
  try {
    const profile = await candidateService.updateCandidateProfile(req.user!.id, req.body);
    sendSuccess(res, { profile }, 200, 'Profile updated successfully');
  } catch (err) {
    next(err);
  }
}

export async function getDashboard(req: Request, res: Response, next: NextFunction) {
  try {
    const dashboard = await candidateService.getCandidateDashboardStats(req.user!.id);
    sendSuccess(res, dashboard);
  } catch (err) {
    next(err);
  }
}
