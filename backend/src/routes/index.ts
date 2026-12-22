import { Router } from 'express';
import authRoutes from './auth.routes';
import candidateRoutes from './candidate.routes';
import recruiterRoutes from './recruiter.routes';
import companyRoutes from './company.routes';
import jobRoutes from './job.routes';
import resumeRoutes from './resume.routes';
import applicationRoutes from './application.routes';
import interviewRoutes from './interview.routes';
import notificationRoutes from './notification.routes';
import savedJobRoutes from './savedJob.routes';
import matchingRoutes from './matching.routes';
import adminRoutes from './admin.routes';

const router = Router();

router.get('/health', (_req, res) => {
  res.json({
    success: true,
    service: 'SmartHire API',
    status: 'healthy',
    timestamp: new Date().toISOString(),
  });
});

router.use('/auth', authRoutes);
router.use('/candidates', candidateRoutes);
router.use('/recruiters', recruiterRoutes);
router.use('/companies', companyRoutes);
router.use('/jobs', jobRoutes);
router.use('/resumes', resumeRoutes);
router.use('/applications', applicationRoutes);
router.use('/interviews', interviewRoutes);
router.use('/notifications', notificationRoutes);
router.use('/saved-jobs', savedJobRoutes);
router.use('/matching', matchingRoutes);
router.use('/admin', adminRoutes);

export default router;
