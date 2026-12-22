import { Request, Response, NextFunction } from 'express';
import * as authService from '../services/auth.service';
import { sendSuccess } from '../utils/apiResponse';

export async function registerCandidate(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await authService.registerCandidate(req.body);
    sendSuccess(res, result, 201, 'Candidate account created successfully');
  } catch (err) {
    next(err);
  }
}

export async function registerRecruiter(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await authService.registerRecruiter(req.body);
    sendSuccess(res, result, 201, 'Recruiter account created successfully');
  } catch (err) {
    next(err);
  }
}

export async function login(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await authService.loginUser(req.body);
    sendSuccess(res, result, 200, 'Login successful');
  } catch (err) {
    next(err);
  }
}

export async function me(req: Request, res: Response, next: NextFunction) {
  try {
    const user = await authService.getCurrentUser(req.user!.id);
    sendSuccess(res, { user });
  } catch (err) {
    next(err);
  }
}

export async function changePassword(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await authService.changePassword(
      req.user!.id,
      req.body.currentPassword,
      req.body.newPassword
    );
    sendSuccess(res, result, 200, result.message);
  } catch (err) {
    next(err);
  }
}

export async function logout(_req: Request, res: Response) {
  sendSuccess(res, { message: 'Logged out successfully' });
}
