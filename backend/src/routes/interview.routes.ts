import { Router } from 'express';
import * as interviewController from '../controllers/interview.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { createInterviewSchema, updateInterviewSchema } from '../validators/interview.validator';

const router = Router();

router.use(authenticate);
router.get('/', interviewController.listMine);
router.post('/', authorize('RECRUITER', 'ADMIN'), validate({ body: createInterviewSchema }), interviewController.schedule);
router.put('/:id', authorize('RECRUITER', 'ADMIN'), validate({ body: updateInterviewSchema }), interviewController.update);

export default router;
