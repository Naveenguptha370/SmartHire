import { Request, Response, NextFunction } from 'express';
import * as jobService from '../services/job.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function listPublic(req: Request, res: Response, next: NextFunction) {
  try {
    const { jobs, meta } = await jobService.listPublicJobs(req.query as any);
    sendSuccess(res, { jobs }, 200, undefined, meta);
  } catch (err) {
    next(err);
  }
}

export async function getById(req: Request, res: Response, next: NextFunction) {
  try {
    const job = await jobService.getJobById(String(req.params.id), req.user?.id);
    sendSuccess(res, { job });
  } catch (err) {
    next(err);
  }
}

export async function listMine(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.recruiterProfileId) {
      throw ApiError.forbidden('Recruiter profile required');
    }
    const jobs = await jobService.listRecruiterJobs(req.user.recruiterProfileId);
    sendSuccess(res, { jobs });
  } catch (err) {
    next(err);
  }
}

export async function create(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.recruiterProfileId) {
      throw ApiError.forbidden('Recruiter profile required');
    }
    const job = await jobService.createJob(
      req.user.recruiterProfileId,
      req.user.companyId,
      req.body
    );
    sendSuccess(res, { job }, 201, 'Job created successfully');
  } catch (err) {
    next(err);
  }
}

export async function update(req: Request, res: Response, next: NextFunction) {
  try {
    const job = await jobService.updateJob(
      String(req.params.id),
      req.user!.recruiterProfileId || '',
      req.user!.role,
      req.body
    );
    sendSuccess(res, { job }, 200, 'Job updated successfully');
  } catch (err) {
    next(err);
  }
}

export async function remove(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await jobService.deleteJob(
      String(req.params.id),
      req.user!.recruiterProfileId || '',
      req.user!.role
    );
    sendSuccess(res, result, 200, result.message);
  } catch (err) {
    next(err);
  }
}

export async function listSkills(_req: Request, res: Response, next: NextFunction) {
  try {
    const skills = await jobService.listAvailableSkills();
    sendSuccess(res, { skills });
  } catch (err) {
    next(err);
  }
}
