import { Router } from 'express';
import * as adminController from '../controllers/admin.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { updateUserStatusSchema, moderateJobSchema } from '../validators/admin.validator';

const router = Router();

router.use(authenticate, authorize('ADMIN'));
router.get('/analytics', adminController.getAnalytics);
router.get('/users', adminController.listUsers);
router.patch('/users/:id', validate({ body: updateUserStatusSchema }), adminController.updateUser);
router.get('/jobs', adminController.listJobs);
router.patch('/jobs/:id/moderate', validate({ body: moderateJobSchema }), adminController.moderateJob);
router.get('/applications', adminController.listApplications);
router.get('/audit-logs', adminController.listAuditLogs);

export default router;
