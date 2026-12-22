import { Router } from 'express';
import * as savedJobController from '../controllers/savedJob.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';

const router = Router();

router.use(authenticate, authorize('CANDIDATE'));
router.get('/', savedJobController.list);
router.post('/:jobId', savedJobController.save);
router.delete('/:jobId', savedJobController.remove);

export default router;
