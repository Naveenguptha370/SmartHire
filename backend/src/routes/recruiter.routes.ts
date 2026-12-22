import { Router } from 'express';
import * as recruiterController from '../controllers/recruiter.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { updateRecruiterProfileSchema } from '../validators/profile.validator';

const router = Router();

router.use(authenticate, authorize('RECRUITER'));
router.get('/profile', recruiterController.getProfile);
router.put('/profile', validate({ body: updateRecruiterProfileSchema }), recruiterController.updateProfile);
router.get('/dashboard', recruiterController.getDashboard);

export default router;
