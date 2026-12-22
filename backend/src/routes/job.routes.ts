import { Router } from 'express';
import * as jobController from '../controllers/job.controller';
import { authenticate, authorize, optionalAuthenticate } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { createJobSchema, updateJobSchema, jobQuerySchema } from '../validators/job.validator';

const router = Router();

router.get('/', validate({ query: jobQuerySchema }), jobController.listPublic);
router.get('/meta/skills', jobController.listSkills);
router.get('/recruiter/mine', authenticate, authorize('RECRUITER'), jobController.listMine);
router.get('/:id', optionalAuthenticate, jobController.getById);
router.post('/', authenticate, authorize('RECRUITER'), validate({ body: createJobSchema }), jobController.create);
router.put('/:id', authenticate, authorize('RECRUITER', 'ADMIN'), validate({ body: updateJobSchema }), jobController.update);
router.delete('/:id', authenticate, authorize('RECRUITER', 'ADMIN'), jobController.remove);

export default router;
