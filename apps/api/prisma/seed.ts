import { PrismaClient } from '@prisma/client';
import bcrypt from 'bcryptjs';

const prisma = new PrismaClient();

const SKILLS_CATALOG = [
  { name: 'TypeScript', category: 'LANGUAGE' },
  { name: 'JavaScript', category: 'LANGUAGE' },
  { name: 'Python', category: 'LANGUAGE' },
  { name: 'Java', category: 'LANGUAGE' },
  { name: 'Go', category: 'LANGUAGE' },
  { name: 'SQL', category: 'DATABASE' },
  { name: 'React', category: 'FRONTEND' },
  { name: 'Next.js', category: 'FRONTEND' },
  { name: 'Tailwind CSS', category: 'FRONTEND' },
  { name: 'HTML', category: 'FRONTEND' },
  { name: 'CSS', category: 'FRONTEND' },
  { name: 'Node.js', category: 'BACKEND' },
  { name: 'Express.js', category: 'BACKEND' },
  { name: 'REST API', category: 'BACKEND' },
  { name: 'GraphQL', category: 'BACKEND' },
  { name: 'PostgreSQL', category: 'DATABASE' },
  { name: 'SQLite', category: 'DATABASE' },
  { name: 'MongoDB', category: 'DATABASE' },
  { name: 'Prisma', category: 'DATABASE' },
  { name: 'Redis', category: 'DATABASE' },
  { name: 'Docker', category: 'DEVOPS' },
  { name: 'Kubernetes', category: 'DEVOPS' },
  { name: 'AWS', category: 'CLOUD' },
  { name: 'Git', category: 'TOOLS' },
  { name: 'CI/CD', category: 'DEVOPS' },
  { name: 'Machine Learning', category: 'AI' },
  { name: 'PyTorch', category: 'AI' },
  { name: 'NLP', category: 'AI' },
  { name: 'Data Analysis', category: 'DATA' },
  { name: 'Pandas', category: 'DATA' },
  { name: 'System Design', category: 'ARCHITECTURE' },
  { name: 'Agile', category: 'SOFT_SKILL' },
  { name: 'Communication', category: 'SOFT_SKILL' },
  { name: 'Figma', category: 'DESIGN' },
  { name: 'Testing', category: 'QA' },
  { name: 'Vitest', category: 'QA' },
];

async function main() {
  console.log('Seeding SmartHire SQLite database...');

  const passwordHash = await bcrypt.hash('Password123!', 10);

  // 1. Skills
  const skillMap = new Map<string, string>();
  for (const s of SKILLS_CATALOG) {
    const skill = await prisma.skill.upsert({
      where: { name: s.name },
      update: { category: s.category },
      create: s,
    });
    skillMap.set(s.name, skill.id);
  }

  // 2. Admin User
  const admin = await prisma.user.upsert({
    where: { email: 'admin@smarthire.dev' },
    update: {},
    create: {
      email: 'admin@smarthire.dev',
      passwordHash,
      fullName: 'Elena Vance (Admin)',
      role: 'ADMIN',
      phone: '+1-555-0100',
    },
  });

  // 3. Companies
  const companyData = [
    {
      name: 'Nebula Cloud Systems',
      slug: 'nebula-cloud-systems',
      description: 'Enterprise cloud infrastructure and developer productivity platform powering modern engineering teams worldwide.',
      industry: 'Cloud & SaaS',
      size: '250-500',
      location: 'San Francisco, CA',
      website: 'https://nebulacloud.example.com',
      foundedYear: 2019,
    },
    {
      name: 'FinPulse Technologies',
      slug: 'finpulse-technologies',
      description: 'Real-time financial analytics and payment orchestration APIs built for high-growth startups.',
      industry: 'FinTech',
      size: '100-250',
      location: 'New York, NY',
      website: 'https://finpulse.example.com',
      foundedYear: 2020,
    },
    {
      name: 'Cortex AI Labs',
      slug: 'cortex-ai-labs',
      description: 'Applied AI research and tooling company building reliable document understanding and workflow automation.',
      industry: 'Artificial Intelligence',
      size: '50-100',
      location: 'Austin, TX',
      website: 'https://cortexlabs.example.com',
      foundedYear: 2022,
    },
  ];

  const companies = [];
  for (const c of companyData) {
    const company = await prisma.company.upsert({
      where: { slug: c.slug },
      update: c,
      create: c,
    });
    companies.push(company);
  }

  // 4. Recruiters
  const recruiter1User = await prisma.user.upsert({
    where: { email: 'recruiter@smarthire.dev' },
    update: {},
    create: {
      email: 'recruiter@smarthire.dev',
      passwordHash,
      fullName: 'Marcus Chen',
      role: 'RECRUITER',
      phone: '+1-555-0201',
    },
  });

  const recruiter1 = await prisma.recruiterProfile.upsert({
    where: { userId: recruiter1User.id },
    update: { companyId: companies[0].id, isVerified: true },
    create: {
      userId: recruiter1User.id,
      companyId: companies[0].id,
      designation: 'Senior Technical Recruiter',
      department: 'Engineering Talent',
      bio: 'Hiring full-stack, backend, and platform engineers for Nebula Cloud Systems.',
      isVerified: true,
    },
  });

  const recruiter2User = await prisma.user.upsert({
    where: { email: 'sarah.recruiter@smarthire.dev' },
    update: {},
    create: {
      email: 'sarah.recruiter@smarthire.dev',
      passwordHash,
      fullName: 'Sarah Jenkins',
      role: 'RECRUITER',
      phone: '+1-555-0202',
    },
  });

  const recruiter2 = await prisma.recruiterProfile.upsert({
    where: { userId: recruiter2User.id },
    update: { companyId: companies[1].id, isVerified: true },
    create: {
      userId: recruiter2User.id,
      companyId: companies[1].id,
      designation: 'Talent Acquisition Lead',
      department: 'People & Growth',
      bio: 'Connecting top fintech and AI engineers with high-impact product teams.',
      isVerified: true,
    },
  });

  const recruiter3User = await prisma.user.upsert({
    where: { email: 'david.ai@smarthire.dev' },
    update: {},
    create: {
      email: 'david.ai@smarthire.dev',
      passwordHash,
      fullName: 'David Park',
      role: 'RECRUITER',
      phone: '+1-555-0203',
    },
  });

  const recruiter3 = await prisma.recruiterProfile.upsert({
    where: { userId: recruiter3User.id },
    update: { companyId: companies[2].id, isVerified: true },
    create: {
      userId: recruiter3User.id,
      companyId: companies[2].id,
      designation: 'Head of Talent',
      department: 'AI Research & Engineering',
      bio: 'Building applied AI and ML engineering teams at Cortex AI Labs.',
      isVerified: true,
    },
  });

  // 5. Candidates
  const candidate1 = await prisma.user.upsert({
    where: { email: 'candidate@smarthire.dev' },
    update: {},
    create: {
      email: 'candidate@smarthire.dev',
      passwordHash,
      fullName: 'Alex Rivera',
      role: 'CANDIDATE',
      phone: '+1-555-0301',
    },
  });

  await prisma.candidateProfile.upsert({
    where: { userId: candidate1.id },
    update: {},
    create: {
      userId: candidate1.id,
      headline: 'Full-Stack Software Engineer | React, TypeScript & Node.js',
      bio: 'Passionate engineer with 3+ years of experience building scalable web applications, REST APIs, and responsive SaaS dashboards.',
      location: 'San Francisco, CA',
      yearsExperience: 3,
      currentTitle: 'Software Engineer',
      expectedSalary: 125000,
      linkedinUrl: 'https://linkedin.com/in/alex-rivera-demo',
      githubUrl: 'https://github.com/alex-rivera-demo',
      education: 'B.S. in Computer Science, State University',
      skillsText: 'TypeScript, JavaScript, React, Node.js, Express.js, SQL, Prisma, Tailwind CSS, Docker, Git, REST API',
      openToWork: true,
    },
  });

  const candidate2 = await prisma.user.upsert({
    where: { email: 'priya.sharma@smarthire.dev' },
    update: {},
    create: {
      email: 'priya.sharma@smarthire.dev',
      passwordHash,
      fullName: 'Priya Sharma',
      role: 'CANDIDATE',
      phone: '+1-555-0302',
    },
  });

  await prisma.candidateProfile.upsert({
    where: { userId: candidate2.id },
    update: {},
    create: {
      userId: candidate2.id,
      headline: 'ML & Data Engineer | Python, PyTorch & NLP',
      bio: 'Focused on natural language processing, information extraction, and deploying production ML pipelines.',
      location: 'Austin, TX',
      yearsExperience: 4,
      currentTitle: 'Machine Learning Engineer',
      expectedSalary: 145000,
      education: 'M.S. in Data Science',
      skillsText: 'Python, Machine Learning, PyTorch, NLP, Data Analysis, Pandas, SQL, Docker, AWS',
      openToWork: true,
    },
  });

  // 6. Resumes for candidates
  const existingResume1 = await prisma.resume.findFirst({ where: { userId: candidate1.id } });
  const resume1 =
    existingResume1 ??
    (await prisma.resume.create({
      data: {
        userId: candidate1.id,
        title: 'Alex Rivera - Full-Stack Resume 2026',
        fileName: 'alex-rivera-fullstack.pdf',
        storedPath: 'uploads/seed-alex-rivera.pdf',
        mimeType: 'application/pdf',
        fileSize: 184320,
        extractedText:
          'Alex Rivera. Full-Stack Software Engineer with 3 years of experience building web applications using TypeScript, JavaScript, React, Next.js, Node.js, Express.js, REST API, SQL, PostgreSQL, SQLite, Prisma, Tailwind CSS, Docker, Git, CI/CD, and Vitest testing. Strong communication and Agile teamwork skills.',
        experienceYears: 3,
        summary: 'Full-Stack Engineer specializing in React, TypeScript, Node.js, and relational databases.',
        isPrimary: true,
      },
    }));

  const alexSkills = [
    'TypeScript',
    'JavaScript',
    'React',
    'Node.js',
    'Express.js',
    'REST API',
    'SQL',
    'Prisma',
    'Tailwind CSS',
    'Docker',
    'Git',
    'Testing',
  ];
  for (const name of alexSkills) {
    const skillId = skillMap.get(name);
    if (skillId) {
      await prisma.resumeSkill.upsert({
        where: { resumeId_skillId: { resumeId: resume1.id, skillId } },
        update: {},
        create: { resumeId: resume1.id, skillId, confidence: 0.95 },
      });
    }
  }

  const existingResume2 = await prisma.resume.findFirst({ where: { userId: candidate2.id } });
  const resume2 =
    existingResume2 ??
    (await prisma.resume.create({
      data: {
        userId: candidate2.id,
        title: 'Priya Sharma - ML Engineer CV',
        fileName: 'priya-sharma-ml.pdf',
        storedPath: 'uploads/seed-priya-sharma.pdf',
        mimeType: 'application/pdf',
        fileSize: 215040,
        extractedText:
          'Priya Sharma. Machine Learning Engineer with 4 years of experience in Python, PyTorch, NLP, Machine Learning, Data Analysis, Pandas, SQL, Docker, AWS, and REST API development.',
        experienceYears: 4,
        summary: 'ML Engineer specializing in NLP pipelines and scalable model deployment.',
        isPrimary: true,
      },
    }));

  const priyaSkills = ['Python', 'Machine Learning', 'PyTorch', 'NLP', 'Data Analysis', 'Pandas', 'SQL', 'Docker', 'AWS'];
  for (const name of priyaSkills) {
    const skillId = skillMap.get(name);
    if (skillId) {
      await prisma.resumeSkill.upsert({
        where: { resumeId_skillId: { resumeId: resume2.id, skillId } },
        update: {},
        create: { resumeId: resume2.id, skillId, confidence: 0.95 },
      });
    }
  }

  // 7. Jobs
  const jobSeeds = [
    {
      title: 'Senior Full-Stack Engineer',
      companyId: companies[0].id,
      recruiterId: recruiter1.id,
      location: 'San Francisco, CA',
      salaryMin: 130000,
      salaryMax: 170000,
      experienceMin: 3,
      experienceMax: 7,
      employmentType: 'FULL_TIME',
      isRemote: true,
      description:
        'Join Nebula Cloud Systems to architect and build our next-generation developer control plane. You will own features end-to-end across React, TypeScript, Node.js, and relational databases.',
      responsibilities:
        'Design responsive React interfaces, build resilient Express REST APIs, optimize database schemas, mentor junior engineers, and write automated tests.',
      requirements:
        '3+ years of experience with TypeScript, React, Node.js, REST APIs, and SQL databases. Experience with Docker and CI/CD is a strong plus.',
      skills: ['TypeScript', 'React', 'Node.js', 'Express.js', 'REST API', 'SQL', 'Prisma', 'Docker'],
      viewsCount: 142,
    },
    {
      title: 'Frontend Engineer (React & Tailwind)',
      companyId: companies[0].id,
      recruiterId: recruiter1.id,
      location: 'Remote',
      salaryMin: 105000,
      salaryMax: 135000,
      experienceMin: 2,
      experienceMax: 5,
      employmentType: 'REMOTE',
      isRemote: true,
      description:
        'Craft polished, accessible, and fast web interfaces for thousands of engineering teams using React, TypeScript, and Tailwind CSS.',
      responsibilities:
        'Implement design systems, build interactive charts and workflows, optimize bundle size and rendering performance.',
      requirements: '2+ years with React, TypeScript, Tailwind CSS, HTML, CSS, and modern state management.',
      skills: ['React', 'TypeScript', 'JavaScript', 'Tailwind CSS', 'HTML', 'CSS', 'Figma', 'Testing'],
      viewsCount: 98,
    },
    {
      title: 'Backend Platform Engineer',
      companyId: companies[1].id,
      recruiterId: recruiter2.id,
      location: 'New York, NY',
      salaryMin: 135000,
      salaryMax: 165000,
      experienceMin: 3,
      experienceMax: 6,
      employmentType: 'FULL_TIME',
      isRemote: false,
      description:
        'Build high-throughput financial APIs and reconciliation pipelines powering real-time settlements at FinPulse Technologies.',
      responsibilities:
        'Design fault-tolerant Node.js services, model PostgreSQL schemas, implement observability, and review architecture specs.',
      requirements: 'Strong Node.js, TypeScript, SQL, PostgreSQL, Redis, and System Design experience.',
      skills: ['Node.js', 'TypeScript', 'SQL', 'PostgreSQL', 'Redis', 'Docker', 'System Design', 'REST API'],
      viewsCount: 84,
    },
    {
      title: 'Applied AI / NLP Engineer',
      companyId: companies[2].id,
      recruiterId: recruiter3.id,
      location: 'Austin, TX',
      salaryMin: 145000,
      salaryMax: 190000,
      experienceMin: 3,
      experienceMax: 7,
      employmentType: 'FULL_TIME',
      isRemote: true,
      description:
        'Develop document parsing, semantic skill extraction, and explainable ranking algorithms for enterprise customers.',
      responsibilities:
        'Train and evaluate NLP models, build evaluation harnesses, collaborate with backend engineers on production APIs.',
      requirements: 'Experience with Python, Machine Learning, PyTorch, NLP, Data Analysis, and Docker.',
      skills: ['Python', 'Machine Learning', 'PyTorch', 'NLP', 'Data Analysis', 'Pandas', 'Docker', 'AWS'],
      viewsCount: 167,
    },
    {
      title: 'DevOps & Cloud Infrastructure Engineer',
      companyId: companies[0].id,
      recruiterId: recruiter1.id,
      location: 'Seattle, WA',
      salaryMin: 125000,
      salaryMax: 160000,
      experienceMin: 3,
      experienceMax: 6,
      employmentType: 'FULL_TIME',
      isRemote: true,
      description:
        'Automate deployments, improve reliability, and manage Kubernetes clusters and CI/CD pipelines across multi-region cloud environments.',
      responsibilities:
        'Maintain CI/CD pipelines, containerize services, implement monitoring and incident response playbooks.',
      requirements: 'Hands-on experience with Docker, Kubernetes, AWS, CI/CD, and Git.',
      skills: ['Docker', 'Kubernetes', 'AWS', 'CI/CD', 'Git', 'Python'],
      viewsCount: 64,
    },
    {
      title: 'Data Analyst',
      companyId: companies[1].id,
      recruiterId: recruiter2.id,
      location: 'Chicago, IL',
      salaryMin: 85000,
      salaryMax: 112000,
      experienceMin: 1,
      experienceMax: 4,
      employmentType: 'FULL_TIME',
      isRemote: true,
      description:
        'Turn transactional and product telemetry data into actionable insights for leadership and product managers.',
      responsibilities: 'Write complex SQL queries, build executive dashboards, analyze user funnels and cohorts.',
      requirements: 'Proficiency in SQL, Python, Pandas, Data Analysis, and clear Communication.',
      skills: ['SQL', 'Python', 'Pandas', 'Data Analysis', 'Communication'],
      viewsCount: 73,
    },
    {
      title: 'Software Engineering Intern',
      companyId: companies[2].id,
      recruiterId: recruiter3.id,
      location: 'Austin, TX',
      salaryMin: 45000,
      salaryMax: 60000,
      experienceMin: 0,
      experienceMax: 1,
      employmentType: 'INTERNSHIP',
      isRemote: true,
      description:
        'Twelve-week paid internship working alongside senior engineers on full-stack features and AI evaluation tooling.',
      responsibilities: 'Ship small product features, write unit tests, participate in code reviews and sprint demos.',
      requirements: 'Familiarity with JavaScript, TypeScript, React or Python, and Git.',
      skills: ['JavaScript', 'TypeScript', 'React', 'Python', 'Git', 'Communication'],
      viewsCount: 210,
    },
    {
      title: 'Contract QA Automation Engineer',
      companyId: companies[1].id,
      recruiterId: recruiter2.id,
      location: 'Remote',
      salaryMin: 95000,
      salaryMax: 120000,
      experienceMin: 2,
      experienceMax: 5,
      employmentType: 'CONTRACT',
      isRemote: true,
      description:
        'Strengthen our automated API and end-to-end test suite to keep weekly releases fast and regression-free.',
      responsibilities: 'Design integration tests, integrate Vitest suites into CI/CD, report and verify bug fixes.',
      requirements: 'Experience with TypeScript, Testing, Vitest, REST API testing, and Agile workflows.',
      skills: ['TypeScript', 'Testing', 'Vitest', 'REST API', 'CI/CD', 'Agile'],
      viewsCount: 51,
    },
  ];

  const existingJobs = await prisma.job.findMany();
  const createdJobs = [...existingJobs];

  if (existingJobs.length === 0) {
    const deadline = new Date();
    deadline.setDate(deadline.getDate() + 45);

    for (const j of jobSeeds) {
      const { skills, ...jobFields } = j;
      const job = await prisma.job.create({
        data: {
          ...jobFields,
          status: 'PUBLISHED',
          applicationDeadline: deadline,
        },
      });
      createdJobs.push(job);

      for (let i = 0; i < skills.length; i++) {
        const skillId = skillMap.get(skills[i]);
        if (skillId) {
          await prisma.jobSkill.create({
            data: {
              jobId: job.id,
              skillId,
              isRequired: i < 5,
              weight: i < 3 ? 2 : 1,
            },
          });
        }
      }
    }
  }

  // 8. Applications, Saved Jobs, Interviews, Notifications
  const existingApps = await prisma.application.count();
  if (existingApps === 0 && createdJobs.length >= 4) {
    const app1 = await prisma.application.create({
      data: {
        jobId: createdJobs[0].id,
        candidateId: candidate1.id,
        resumeId: resume1.id,
        coverLetter: 'Excited to contribute my full-stack TypeScript, React, and Node.js experience to Nebula Cloud Systems.',
        status: 'INTERVIEW_SCHEDULED',
        matchScore: 92,
        matchBreakdown: JSON.stringify({
          skillScore: 96,
          experienceScore: 100,
          keywordScore: 84,
          provider: 'local-deterministic-v1',
        }),
        recruiterNotes: 'Strong full-stack match and clean portfolio projects.',
      },
    });

    await prisma.interview.create({
      data: {
        applicationId: app1.id,
        scheduledAt: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000),
        durationMinutes: 60,
        type: 'ONLINE',
        meetingLink: 'https://meet.example.com/smarthire-tech-round',
        status: 'SCHEDULED',
        interviewerName: 'Marcus Chen & Staff Engineer',
      },
    });

    await prisma.application.create({
      data: {
        jobId: createdJobs[1].id,
        candidateId: candidate1.id,
        resumeId: resume1.id,
        coverLetter: 'I love crafting accessible, fast React and Tailwind CSS interfaces.',
        status: 'SHORTLISTED',
        matchScore: 86,
        matchBreakdown: JSON.stringify({
          skillScore: 82,
          experienceScore: 100,
          keywordScore: 78,
          provider: 'local-deterministic-v1',
        }),
      },
    });

    await prisma.application.create({
      data: {
        jobId: createdJobs[3].id,
        candidateId: candidate2.id,
        resumeId: resume2.id,
        coverLetter: 'Bringing 4 years of production NLP and PyTorch experience.',
        status: 'UNDER_REVIEW',
        matchScore: 94,
        matchBreakdown: JSON.stringify({
          skillScore: 98,
          experienceScore: 100,
          keywordScore: 88,
          provider: 'local-deterministic-v1',
        }),
      },
    });

    await prisma.savedJob.create({
      data: { userId: candidate1.id, jobId: createdJobs[2].id },
    });

    await prisma.notification.createMany({
      data: [
        {
          userId: candidate1.id,
          type: 'INTERVIEW_SCHEDULED',
          title: 'Interview Scheduled',
          message: 'Your online technical interview for Senior Full-Stack Engineer has been scheduled.',
          link: '/candidate/applications',
          isRead: false,
        },
        {
          userId: candidate1.id,
          type: 'STATUS_CHANGED',
          title: 'Application Shortlisted',
          message: 'Congratulations! You have been shortlisted for Frontend Engineer (React & Tailwind).',
          link: '/candidate/applications',
          isRead: false,
        },
        {
          userId: recruiter1User.id,
          type: 'APPLICATION_SUBMITTED',
          title: 'New High-Match Applicant',
          message: 'Alex Rivera applied to Senior Full-Stack Engineer with a 92% match score.',
          link: '/recruiter/applicants',
          isRead: false,
        },
      ],
    });

    await prisma.jobView.create({
      data: { jobId: createdJobs[0].id, userId: candidate1.id },
    });

    await prisma.auditLog.create({
      data: {
        userId: admin.id,
        action: 'SEED_DATABASE',
        entityType: 'SYSTEM',
        details: 'Initial realistic demo dataset seeded into SQLite.',
      },
    });
  }

  console.log('Seed completed successfully.');
  console.log('Demo Accounts (password: Password123!):');
  console.log('  Admin:     admin@smarthire.dev');
  console.log('  Recruiter: recruiter@smarthire.dev');
  console.log('  Candidate: candidate@smarthire.dev');
}

main()
  .catch((e) => {
    console.error('Seed error:', e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
