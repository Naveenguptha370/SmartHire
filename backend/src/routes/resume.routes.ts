import { Router } from 'express';
import * as resumeController from '../controllers/resume.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';
import { resumeUpload } from '../middleware/upload.middleware';

const router = Router();

router.use(authenticate);
router.post('/upload', authorize('CANDIDATE'), resumeUpload.single('resume'), resumeController.upload);
router.get('/mine', authorize('CANDIDATE'), resumeController.listMine);
router.patch('/:id/primary', authorize('CANDIDATE'), resumeController.setPrimary);
router.delete('/:id', authorize('CANDIDATE'), resumeController.remove);
router.get('/:id', authorize('CANDIDATE', 'RECRUITER', 'ADMIN'), resumeController.getById);

export default router;
