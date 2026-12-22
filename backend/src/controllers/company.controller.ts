import { Request, Response, NextFunction } from 'express';
import * as companyService from '../services/company.service';
import { sendSuccess } from '../utils/apiResponse';
import { ApiError } from '../utils/apiError';

export async function list(_req: Request, res: Response, next: NextFunction) {
  try {
    const companies = await companyService.listCompanies();
    sendSuccess(res, { companies });
  } catch (err) {
    next(err);
  }
}

export async function getById(req: Request, res: Response, next: NextFunction) {
  try {
    const company = await companyService.getCompanyById(String(req.params.id));
    sendSuccess(res, { company });
  } catch (err) {
    next(err);
  }
}

export async function updateMyCompany(req: Request, res: Response, next: NextFunction) {
  try {
    if (!req.user?.recruiterProfileId) {
      throw ApiError.forbidden('Only recruiters can update company profiles');
    }
    const company = await companyService.updateRecruiterCompany(
      req.user.recruiterProfileId,
      req.user.companyId,
      req.body
    );
    sendSuccess(res, { company }, 200, 'Company profile saved successfully');
  } catch (err) {
    next(err);
  }
}
