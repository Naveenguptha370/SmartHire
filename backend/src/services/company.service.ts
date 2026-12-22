import { prisma } from '../database/prisma';
import { ApiError } from '../utils/apiError';
import { slugify } from '../utils/sanitize';

export async function listCompanies() {
  return prisma.company.findMany({
    orderBy: { name: 'asc' },
    include: { _count: { select: { jobs: true } } },
  });
}

export async function getCompanyById(id: string) {
  const company = await prisma.company.findUnique({
    where: { id },
    include: {
      jobs: {
        where: { status: 'PUBLISHED' },
        orderBy: { createdAt: 'desc' },
        include: { skills: { include: { skill: true } } },
      },
      _count: { select: { jobs: true, recruiters: true } },
    },
  });
  if (!company) {
    throw ApiError.notFound('Company not found');
  }
  return company;
}

export async function updateRecruiterCompany(
  recruiterProfileId: string,
  companyId: string | null | undefined,
  data: {
    name?: string;
    industry?: string;
    size?: string | null;
    website?: string | null;
    location?: string;
    description?: string | null;
    logoUrl?: string | null;
  }
) {
  if (!companyId) {
    if (!data.name || !data.industry || !data.location) {
      throw ApiError.badRequest('Company name, industry, and location are required to create a company');
    }
    const baseSlug = slugify(data.name) || 'company';
    const existing = await prisma.company.findUnique({ where: { slug: baseSlug } });
    const slug = existing ? `${baseSlug}-${Date.now().toString(36)}` : baseSlug;

    const company = await prisma.company.create({
      data: {
        name: data.name,
        slug,
        industry: data.industry,
        location: data.location,
        size: data.size || null,
        website: data.website || null,
        description: data.description || null,
        logoUrl: data.logoUrl || null,
      },
    });
    await prisma.recruiterProfile.update({
      where: { id: recruiterProfileId },
      data: { companyId: company.id },
    });
    return company;
  }

  return prisma.company.update({
    where: { id: companyId },
    data,
  });
}
