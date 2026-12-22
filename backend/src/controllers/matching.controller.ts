import { Request, Response, NextFunction } from 'express';
import * as matchingService from '../services/matching/matching.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function matchJob(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Only candidates can calculate job match scores');
    }
    const resumeId = typeof req.query.resumeId === 'string' ? req.query.resumeId : undefined;
    const match = await matchingService.calculateJobMatchForCandidate(
      req.user.candidateProfileId,
      String(req.params.jobId),
      resumeId
    );
    sendSuccess(res, { match });
  } catch (err) {
    next(err);
  }
}

export async function recommendations(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const limit = typeof req.query.limit === 'string' ? Math.min(20, parseInt(req.query.limit, 10) || 6) : 6;
    const items = await matchingService.getRecommendedJobsForCandidate(req.user.candidateProfileId, limit);
    sendSuccess(res, { recommendations: items });
  } catch (err) {
    next(err);
  }
}

export async function analyzeJob(req: Request, res: Response, next: NextFunction) {
  try {
    const { description, title } = req.body;
    if (!description || typeof description !== 'string') {
      throw ApiError.badRequest('Job description text is required');
    }
    const analysis = await matchingService.analyzeJobDescription(description, typeof title === 'string' ? title : '');
    sendSuccess(res, { analysis });
  } catch (err) {
    next(err);
  }
}
