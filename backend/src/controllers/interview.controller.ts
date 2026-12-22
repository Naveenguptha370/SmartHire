import { Request, Response, NextFunction } from 'express';
import * as interviewService from '../services/interview.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function schedule(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.recruiterProfileId && req.user?.role !== 'ADMIN') {
      throw ApiError.forbidden('Recruiter profile required');
    }
    const interview = await interviewService.scheduleInterview(
      req.user!.recruiterProfileId || '',
      req.user!.role,
      req.body
    );
    sendSuccess(res, { interview }, 201, 'Interview scheduled successfully');
  } catch (err) {
    next(err);
  }
}

export async function listMine(req: Request, res: Response, next: NextFunction) {
  try {
    if (req.user?.role === 'RECRUITER' && req.user.recruiterProfileId) {
      const interviews = await interviewService.listInterviewsForRecruiter(req.user.recruiterProfileId);
      sendSuccess(res, { interviews });
      return;
    }
    if (req.user?.role === 'CANDIDATE' && req.user.candidateProfileId) {
      const interviews = await interviewService.listInterviewsForCandidate(req.user.candidateProfileId);
      sendSuccess(res, { interviews });
      return;
    }
    sendSuccess(res, { interviews: [] });
  } catch (err) {
    next(err);
  }
}

export async function update(req: Request, res: Response, next: NextFunction) {
  try {
    const interview = await interviewService.updateInterview(
      String(req.params.id),
      req.user!.recruiterProfileId || '',
      req.user!.role,
      req.body
    );
    sendSuccess(res, { interview }, 200, 'Interview updated successfully');
  } catch (err) {
    next(err);
  }
}
