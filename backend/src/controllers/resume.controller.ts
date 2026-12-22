import { Request, Response, NextFunction } from 'express';
import * as resumeService from '../services/resume.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function upload(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Only candidates can upload resumes');
    }
    if (!req.file) {
      throw ApiError.badRequest('Please attach a PDF, DOCX, or TXT resume file');
    }
    const resume = await resumeService.uploadAndParseResume(req.user.candidateProfileId, req.file);
    sendSuccess(res, { resume }, 201, 'Resume uploaded and parsed successfully');
  } catch (err) {
    next(err);
  }
}

export async function listMine(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const resumes = await resumeService.listCandidateResumes(req.user.candidateProfileId);
    sendSuccess(res, { resumes });
  } catch (err) {
    next(err);
  }
}

export async function setPrimary(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const resume = await resumeService.setPrimaryResume(req.user.candidateProfileId, String(req.params.id));
    sendSuccess(res, { resume }, 200, 'Primary resume updated');
  } catch (err) {
    next(err);
  }
}

export async function remove(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.candidateProfileId) {
      throw ApiError.forbidden('Candidate profile required');
    }
    const result = await resumeService.deleteResume(req.user.candidateProfileId, String(req.params.id));
    sendSuccess(res, result, 200, result.message);
  } catch (err) {
    next(err);
  }
}

export async function getById(req: Request, res: Response, next: NextFunction) {
  try {
    const resume = await resumeService.getResumeForAuthorizedUser(
      String(req.params.id),
      req.user!.id,
      req.user!.role,
      req.user!.candidateProfileId,
      req.user!.recruiterProfileId
    );
    sendSuccess(res, { resume });
  } catch (err) {
    next(err);
  }
}
