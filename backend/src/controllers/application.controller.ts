import { Request, Response, NextFunction } from 'express';
import * as applicationService from '../services/application.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function apply(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Only candidates can apply for jobs');
    }
    const result = await applicationService.applyForJob(
      req.user.candidateProfileId,
      req.user.id,
      req.user.fullName,
      req.body
    );
    sendSuccess(res, result, 201, 'Application submitted successfully');
  } catch (err) {
    next(err);
  }
}

export async function listMine(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const applications = await applicationService.listCandidateApplications(req.user.candidateProfileId);
    sendSuccess(res, { applications });
  } catch (err) {
    next(err);
  }
}

export async function withdraw(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const application = await applicationService.withdrawApplication(
      req.user.candidateProfileId,
      String(req.params.id)
    );
    sendSuccess(res, { application }, 200, 'Application withdrawn');
  } catch (err) {
    next(err);
  }
}

export async function listForRecruiter(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.recruiterProfileId) {
      throw ApiError.forbidden('Recruiter profile required');
    }
    const jobId = typeof req.query.jobId === 'string' ? req.query.jobId : undefined;
    const applications = await applicationService.listRecruiterApplicants(req.user.recruiterProfileId, jobId);
    sendSuccess(res, { applications });
  } catch (err) {
    next(err);
  }
}

export async function updateStatus(req: Request, res: Response, next: NextFunction) {
  try {
    const application = await applicationService.updateApplicationStatus(
      String(req.params.id),
      req.user!.recruiterProfileId || '',
      req.user!.role,
      req.body.status,
      req.body.recruiterNotes
    );
    sendSuccess(res, { application }, 200, 'Application status updated');
  } catch (err) {
    next(err);
  }
}
