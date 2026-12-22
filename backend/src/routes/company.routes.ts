import { Router } from 'express';
import * as companyController from '../controllers/company.controller';
import { authenticate, authorize } from '../middleware/auth.middleware';
import { validate } from '../middleware/validate.middleware';
import { updateCompanySchema } from '../validators/company.validator';

const router = Router();

router.get('/', companyController.list);
router.get('/:id', companyController.getById);
router.put('/me/profile', authenticate, authorize('RECRUITER'), validate({ body: updateCompanySchema }), companyController.updateMyCompany);

export default router;
