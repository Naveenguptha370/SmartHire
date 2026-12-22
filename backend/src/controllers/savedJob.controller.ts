import { Request, Response, NextFunction } from 'express';
import * as savedJobService from '../services/savedJob.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function list(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const savedJobs = await savedJobService.listSavedJobs(req.user.candidateProfileId);
    sendSuccess(res, { savedJobs });
  } catch (err) {
    next(err);
  }
}

export async function save(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const saved = await savedJobService.saveJob(req.user.candidateProfileId, String(req.params.jobId));
    sendSuccess(res, { savedJob: saved }, 201, 'Job saved successfully');
  } catch (err) {
    next(err);
  }
}

export async function remove(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const result = await savedJobService.unsaveJob(req.user.candidateProfileId, String(req.params.jobId));
    sendSuccess(res, result);
  } catch (err) {
    next(err);
  }
}
