import { Router } from 'express';
import * as applicationController from '../controllers/application.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { createApplicationSchema, updateApplicationStatusSchema } from '../validators/application.validator';

const router = Router();

router.use(authenticate);
router.post('/', authorize('CANDIDATE'), validate({ body: createApplicationSchema }), applicationController.apply);
router.get('/mine', authorize('CANDIDATE'), applicationController.listMine);
router.patch('/:id/withdraw', authorize('CANDIDATE'), applicationController.withdraw);
router.get('/recruiter', authorize('RECRUITER'), applicationController.listForRecruiter);
router.patch('/:id/status', authorize('RECRUITER', 'ADMIN'), validate({ body: updateApplicationStatusSchema }), applicationController.updateStatus);

export default router;
