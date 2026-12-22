import { Router } from 'express';
import * as candidateController from '../controllers/candidate.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { updateCandidateProfileSchema } from '../validators/profile.validator';

const router = Router();

router.use(authenticate, authorize('CANDIDATE'));
router.get('/profile', candidateController.getProfile);
router.put('/profile', validate({ body: updateCandidateProfileSchema }), candidateController.updateProfile);
router.get('/dashboard', candidateController.getDashboard);

export default router;
