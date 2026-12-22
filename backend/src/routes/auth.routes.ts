import { Router } from 'express';
import * as authController from '../controllers/auth.controller';
import { authenticate } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { authRateLimiter } from '../middleware/rateLimit.middleware';
import {
  registerCandidateSchema,
  registerRecruiterSchema,
  loginSchema,
  changePasswordSchema,
} from '../validators/auth.validator';

const router = Router();

router.post('/register/candidate', authRateLimiter, validate({ body: registerCandidateSchema }), authController.registerCandidate);
router.post('/register/recruiter', authRateLimiter, validate({ body: registerRecruiterSchema }), authController.registerRecruiter);
router.post('/login', authRateLimiter, validate({ body: loginSchema }), authController.login);
router.post('/logout', authenticate, authController.logout);
router.get('/me', authenticate, authController.me);
router.put('/change-password', authenticate, validate({ body: changePasswordSchema }), authController.changePassword);

export default router;
