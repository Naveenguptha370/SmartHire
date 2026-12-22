import { Router } from 'express';
import * as matchingController from '../controllers/matching.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';

const router = Router();

router.use(authenticate);
router.get('/job/:jobId', authorize('CANDIDATE'), matchingController.matchJob);
router.get('/recommendations', authorize('CANDIDATE'), matchingController.recommendations);
router.post('/analyze-job', authorize('RECRUITER', 'ADMIN'), matchingController.analyzeJob);

export default router;
