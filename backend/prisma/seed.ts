import { PrismaClient } from '@prisma/client';
import bcrypt from 'bcryptjs';
import { SKILL_CATALOG, extractSkillsFromText } from '../src/utils/skillCatalog';

const prisma = new PrismaClient();

async function main() {
  console.log('Seeding SmartHire SQLite database...');

  // 1. Seed skills catalog
  const skillMap = new Map<string, string>();
  for (const s of SKILL_CATALOG) {
    const skill = await prisma.skill.upsert({
      where: { name: s.name },
      update: { category: s.category },
      create: { name: s.name, category: s.category },
    });
    skillMap.set(s.name, skill.id);
  }

  const hash = (pw: string) => bcrypt.hashSync(pw, 10);

  // 2. Admin user
  const admin = await prisma.user.upsert({
    where: { email: 'admin@smarthire.dev' },
    update: {},
    create: {
      email: 'admin@smarthire.dev',
      passwordHash: hash('Admin@123'),
      fullName: 'SmartHire Administrator',
      role: 'ADMIN',
    },
  });

  // 3. Companies
  const technova = await prisma.company.upsert({
    where: { slug: 'technova-labs' },
    update: {},
    create: {
      name: 'TechNova Labs',
      slug: 'technova-labs',
      industry: 'Artificial Intelligence & SaaS',
      size: '51-200',
      website: 'https://technovalabs.example.com',
      location: 'San Francisco, CA',
      description: 'TechNova Labs builds developer-first AI workflow automation and analytics products used by engineering teams worldwide.',
      verified: true,
    },
  });

  const cloudscale = await prisma.company.upsert({
    where: { slug: 'cloudscale-systems' },
    update: {},
    create: {
      name: 'CloudScale Systems',
      slug: 'cloudscale-systems',
      industry: 'Cloud Infrastructure',
      size: '201-500',
      website: 'https://cloudscale.example.com',
      location: 'Austin, TX',
      description: 'CloudScale Systems delivers resilient Kubernetes-native infrastructure and observability platforms at global scale.',
      verified: true,
    },
  });

  const finpulse = await prisma.company.upsert({
    where: { slug: 'finpulse-analytics' },
    update: {},
    create: {
      name: 'FinPulse Analytics',
      slug: 'finpulse-analytics',
      industry: 'FinTech',
      size: '51-200',
      website: 'https://finpulse.example.com',
      location: 'New York, NY',
      description: 'FinPulse Analytics empowers modern finance teams with real-time forecasting, risk intelligence, and automated compliance.',
      verified: true,
    },
  });

  // 4. Recruiters
  const recruiter1User = await prisma.user.upsert({
    where: { email: 'recruiter@technova.dev' },
    update: {},
    create: {
      email: 'recruiter@technova.dev',
      passwordHash: hash('Recruiter@123'),
      fullName: 'Elena Rostova',
      role: 'RECRUITER',
      recruiterProfile: {
        create: {
          companyId: technova.id,
          title: 'Senior Technical Recruiter',
          phone: '+1-415-555-0142',
          bio: 'Hiring full-stack engineers, AI researchers, and product designers for TechNova Labs.',
          linkedinUrl: 'https://linkedin.com/in/elena-rostova-demo',
        },
      },
    },
    include: { recruiterProfile: true },
  });

  const recruiter2User = await prisma.user.upsert({
    where: { email: 'recruiter@cloudscale.dev' },
    update: {},
    create: {
      email: 'recruiter@cloudscale.dev',
      passwordHash: hash('Recruiter@123'),
      fullName: 'David Kim',
      role: 'RECRUITER',
      recruiterProfile: {
        create: {
          companyId: cloudscale.id,
          title: 'Head of Talent Acquisition',
          phone: '+1-512-555-0198',
          bio: 'Leading engineering recruitment across cloud infrastructure, backend, and SRE teams.',
          linkedinUrl: 'https://linkedin.com/in/david-kim-demo',
        },
      },
    },
    include: { recruiterProfile: true },
  });

  const rec1Id = recruiter1User.recruiterProfile!.id;
  const rec2Id = recruiter2User.recruiterProfile!.id;

  // 5. Candidates
  const cand1User = await prisma.user.upsert({
    where: { email: 'alex@candidate.dev' },
    update: {},
    create: {
      email: 'alex@candidate.dev',
      passwordHash: hash('Candidate@123'),
      fullName: 'Alex Mercer',
      role: 'CANDIDATE',
      candidateProfile: {
        create: {
          headline: 'Full-Stack TypeScript Engineer (React, Node.js, Prisma)',
          bio: 'Software engineer with 3 years of experience building responsive web applications, REST APIs, and scalable backend services.',
          phone: '+1-415-555-0111',
          location: 'San Francisco, CA',
          experienceYears: 3,
          education: 'B.S. in Computer Science, UC Berkeley',
          linkedinUrl: 'https://linkedin.com/in/alex-mercer-demo',
          githubUrl: 'https://github.com/alex-mercer-demo',
          expectedSalary: 125000,
          availability: 'TWO_WEEKS',
          preferredType: 'FULL_TIME',
          skillsSummary: 'TypeScript, React, Node.js, Express.js, SQL, PostgreSQL, Prisma, Tailwind CSS, Docker, Git',
        },
      },
    },
    include: { candidateProfile: true },
  });

  const cand2User = await prisma.user.upsert({
    where: { email: 'priya@candidate.dev' },
    update: {},
    create: {
      email: 'priya@candidate.dev',
      passwordHash: hash('Candidate@123'),
      fullName: 'Priya Sharma',
      role: 'CANDIDATE',
      candidateProfile: {
        create: {
          headline: 'AI & Machine Learning Engineer (Python, PyTorch, LLM)',
          bio: 'ML engineer passionate about NLP, retrieval-augmented generation, and deploying production inference pipelines.',
          phone: '+1-650-555-0174',
          location: 'Remote',
          experienceYears: 4,
          education: 'M.S. in Data Science, Stanford University',
          linkedinUrl: 'https://linkedin.com/in/priya-sharma-demo',
          githubUrl: 'https://github.com/priya-sharma-demo',
          expectedSalary: 155000,
          availability: 'ONE_MONTH',
          preferredType: 'REMOTE',
          skillsSummary: 'Python, Machine Learning, Deep Learning, NLP, LLM, PyTorch, FastAPI, Docker, AWS, SQL',
        },
      },
    },
    include: { candidateProfile: true },
  });

  const cand3User = await prisma.user.upsert({
    where: { email: 'marcus@candidate.dev' },
    update: {},
    create: {
      email: 'marcus@candidate.dev',
      passwordHash: hash('Candidate@123'),
      fullName: 'Marcus Johnson',
      role: 'CANDIDATE',
      candidateProfile: {
        create: {
          headline: 'DevOps & Backend Engineer (Go, Kubernetes, AWS)',
          bio: 'Infrastructure-focused engineer automating CI/CD pipelines, monitoring clusters, and hardening production cloud systems.',
          phone: '+1-512-555-0155',
          location: 'Austin, TX',
          experienceYears: 5,
          education: 'B.S. in Software Engineering, UT Austin',
          expectedSalary: 148000,
          availability: 'IMMEDIATE',
          preferredType: 'FULL_TIME',
          skillsSummary: 'Go, Docker, Kubernetes, AWS, Terraform, CI/CD, Linux, PostgreSQL, Microservices',
        },
      },
    },
    include: { candidateProfile: true },
  });

  const cand1Id = cand1User.candidateProfile!.id;
  const cand2Id = cand2User.candidateProfile!.id;
  const cand3Id = cand3User.candidateProfile!.id;

  // 6. Seed Resumes for candidates
  const seedResume = async (candidateId: string, storedName: string, originalName: string, text: string) => {
    const existing = await prisma.resume.findUnique({ where: { storedName } });
    if (existing) return existing;

    const resume = await prisma.resume.create({
      data: {
        candidateId,
        originalName,
        storedName,
        mimeType: 'application/pdf',
        fileSize: Buffer.byteLength(text, 'utf8'),
        storagePath: `uploads/${storedName}`,
        extractedText: text,
        isPrimary: true,
      },
    });

    const detected = extractSkillsFromText(text);
    for (const s of detected) {
      const skillId = skillMap.get(s.name);
      if (skillId) {
        await prisma.resumeSkill.upsert({
          where: { resumeId_skillId: { resumeId: resume.id, skillId } },
          update: { confidence: s.confidence },
          create: { resumeId: resume.id, skillId, confidence: s.confidence },
        });
      }
    }
    return resume;
  };

  const resume1 = await seedResume(
    cand1Id,
    'seed-alex-mercer-resume.pdf',
    'Alex_Mercer_Resume_2026.pdf',
    `Alex Mercer - Full-Stack Software Engineer
Summary: 3 years building scalable SaaS platforms using TypeScript, React, Node.js, Express.js, Prisma, SQL, PostgreSQL, and Tailwind CSS.
Skills: JavaScript, TypeScript, React, Next.js, Node.js, Express.js, REST API, SQL, PostgreSQL, SQLite, Prisma, Tailwind CSS, Docker, Git, CI/CD, Vitest, System Design, Agile, Communication, Teamwork.
Experience: Software Engineer at WebFlowDemo (2023-2026) - Built REST APIs, optimized SQL queries, shipped responsive React dashboards, reduced latency by 38%.`
  );

  const resume2 = await seedResume(
    cand2Id,
    'seed-priya-sharma-resume.pdf',
    'Priya_Sharma_AI_Resume.pdf',
    `Priya Sharma - Machine Learning & AI Engineer
Summary: 4 years delivering production NLP and LLM solutions with Python, PyTorch, TensorFlow, FastAPI, Docker, AWS, and PostgreSQL.
Skills: Python, Machine Learning, Deep Learning, NLP, LLM, PyTorch, TensorFlow, Pandas, FastAPI, REST API, Docker, AWS, SQL, PostgreSQL, Data Analysis, Git, Problem Solving, Leadership.`
  );

  const resume3 = await seedResume(
    cand3Id,
    'seed-marcus-johnson-resume.pdf',
    'Marcus_Johnson_DevOps_Resume.pdf',
    `Marcus Johnson - Senior Cloud & DevOps Engineer
Summary: 5 years managing high-availability microservices with Go, Docker, Kubernetes, AWS, Terraform, CI/CD, Linux, Redis, and PostgreSQL.
Skills: Go, Docker, Kubernetes, AWS, Terraform, CI/CD, Linux, Microservices, PostgreSQL, Redis, Python, Cybersecurity, System Design, Git.`
  );

  // 7. Jobs
  const existingJobsCount = await prisma.job.count();
  if (existingJobsCount === 0) {
    const futureDate = (days: number) => new Date(Date.now() + days * 24 * 60 * 60 * 1000);

    const jobDefs = [
      {
        recruiterId: rec1Id,
        companyId: technova.id,
        title: 'Senior Full-Stack Engineer (React & Node.js)',
        description: 'Build and scale TechNova’s core AI job intelligence platform using React, TypeScript, Node.js, Express, and relational databases. Collaborate closely with product and ML teams to deliver intuitive SaaS workflows.',
        requirements: '3+ years of production full-stack experience with React, TypeScript, and Node.js. Strong knowledge of REST APIs, SQL databases, and automated testing.',
        responsibilities: 'Architect modular APIs, craft accessible React interfaces, mentor junior engineers, and maintain CI/CD pipelines.',
        location: 'San Francisco, CA',
        salaryMin: 130000,
        salaryMax: 165000,
        experienceMin: 3,
        experienceMax: 6,
        employmentType: 'FULL_TIME',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(45),
        viewsCount: 142,
        skills: ['TypeScript', 'React', 'Node.js', 'Express.js', 'SQL', 'PostgreSQL', 'Prisma', 'Tailwind CSS', 'Docker', 'REST API'],
      },
      {
        recruiterId: rec1Id,
        companyId: technova.id,
        title: 'AI / NLP Engineer (LLMs & Python)',
        description: 'Design resume parsing pipelines, semantic matching engines, and recommendation models powering our talent marketplace.',
        requirements: '3+ years in Python, NLP, Machine Learning, and deploying LLM-powered APIs in production.',
        responsibilities: 'Fine-tune evaluation pipelines, optimize vector & heuristic matching, and monitor model quality.',
        location: 'Remote',
        salaryMin: 145000,
        salaryMax: 185000,
        experienceMin: 3,
        experienceMax: 7,
        employmentType: 'REMOTE',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(60),
        viewsCount: 215,
        skills: ['Python', 'Machine Learning', 'NLP', 'LLM', 'PyTorch', 'FastAPI', 'Docker', 'AWS', 'SQL'],
      },
      {
        recruiterId: rec1Id,
        companyId: finpulse.id,
        title: 'Frontend Engineer (TypeScript & Data Viz)',
        description: 'Create responsive financial dashboards with interactive charts, clean design systems, and real-time portfolio analytics.',
        requirements: '2+ years with React, TypeScript, Tailwind CSS, and state management.',
        responsibilities: 'Deliver high-performance UI components, collaborate with UX designers, and improve web accessibility.',
        location: 'New York, NY',
        salaryMin: 110000,
        salaryMax: 140000,
        experienceMin: 2,
        experienceMax: 5,
        employmentType: 'FULL_TIME',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(30),
        viewsCount: 98,
        skills: ['TypeScript', 'React', 'JavaScript', 'Tailwind CSS', 'HTML', 'CSS', 'REST API', 'Git'],
      },
      {
        recruiterId: rec2Id,
        companyId: cloudscale.id,
        title: 'Backend Engineer (Go & Microservices)',
        description: 'Own distributed telemetry ingestion services handling millions of events per minute across global Kubernetes clusters.',
        requirements: '4+ years building backend microservices with Go or Node.js, PostgreSQL, Redis, and Docker.',
        responsibilities: 'Design resilient APIs, tune database performance, and lead incident postmortems.',
        location: 'Austin, TX',
        salaryMin: 138000,
        salaryMax: 172000,
        experienceMin: 4,
        experienceMax: 8,
        employmentType: 'FULL_TIME',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(50),
        viewsCount: 164,
        skills: ['Go', 'Microservices', 'Docker', 'Kubernetes', 'PostgreSQL', 'Redis', 'System Design', 'AWS'],
      },
      {
        recruiterId: rec2Id,
        companyId: cloudscale.id,
        title: 'DevOps & Site Reliability Engineer',
        description: 'Automate infrastructure-as-code, strengthen observability, and accelerate developer deployments across multi-region cloud environments.',
        requirements: '3+ years with Kubernetes, Terraform, AWS, Linux, and CI/CD pipelines.',
        responsibilities: 'Maintain 99.95% uptime SLAs, automate deployments, and harden cluster security.',
        location: 'Remote',
        salaryMin: 128000,
        salaryMax: 160000,
        experienceMin: 3,
        experienceMax: 7,
        employmentType: 'REMOTE',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(40),
        viewsCount: 121,
        skills: ['Docker', 'Kubernetes', 'AWS', 'Terraform', 'CI/CD', 'Linux', 'Cybersecurity', 'Git'],
      },
      {
        recruiterId: rec1Id,
        companyId: technova.id,
        title: 'Software Engineering Intern (Full-Stack)',
        description: 'Join our summer engineering cohort to ship real features across our React frontend and Express/Prisma backend.',
        requirements: 'Currently pursuing a CS/Engineering degree with foundational JavaScript, TypeScript, and Git knowledge.',
        responsibilities: 'Pair with senior mentors, write unit tests, and participate in code reviews.',
        location: 'San Francisco, CA',
        salaryMin: 45000,
        salaryMax: 60000,
        experienceMin: 0,
        experienceMax: 1,
        employmentType: 'INTERNSHIP',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(25),
        viewsCount: 289,
        skills: ['JavaScript', 'TypeScript', 'React', 'Node.js', 'Git', 'SQL', 'Teamwork'],
      },
      {
        recruiterId: rec2Id,
        companyId: cloudscale.id,
        title: 'Cloud Security Consultant (Contract)',
        description: 'Conduct security architecture reviews, threat modeling, and IAM hardening for enterprise Kubernetes deployments.',
        requirements: '4+ years in cloud cybersecurity, AWS IAM, Linux, and DevSecOps practices.',
        responsibilities: 'Audit infrastructure configs, propose mitigations, and collaborate with SRE leads.',
        location: 'Remote',
        salaryMin: 120000,
        salaryMax: 155000,
        experienceMin: 4,
        experienceMax: 10,
        employmentType: 'CONTRACT',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(35),
        viewsCount: 74,
        skills: ['Cybersecurity', 'AWS', 'Kubernetes', 'Linux', 'Terraform', 'CI/CD', 'Communication'],
      },
      {
        recruiterId: rec1Id,
        companyId: finpulse.id,
        title: 'Data Analytics Engineer',
        description: 'Transform raw transaction streams into clean analytical models driving executive dashboards and customer insights.',
        requirements: '2+ years with SQL, Python, Pandas, and modern data warehousing workflows.',
        responsibilities: 'Build ETL pipelines, validate data quality, and partner with product managers.',
        location: 'New York, NY',
        salaryMin: 105000,
        salaryMax: 135000,
        experienceMin: 2,
        experienceMax: 5,
        employmentType: 'FULL_TIME',
        status: 'PUBLISHED',
        applicationDeadline: futureDate(42),
        viewsCount: 83,
        skills: ['SQL', 'Python', 'Pandas', 'Data Analysis', 'PostgreSQL', 'AWS', 'Communication'],
      },
      {
        recruiterId: rec1Id,
        companyId: technova.id,
        title: 'Product Designer (Draft Role)',
        description: 'Draft position for upcoming design systems initiative.',
        requirements: '3+ years with Figma and SaaS UI/UX design.',
        location: 'San Francisco, CA',
        salaryMin: 115000,
        salaryMax: 145000,
        experienceMin: 3,
        experienceMax: 6,
        employmentType: 'FULL_TIME',
        status: 'DRAFT',
        applicationDeadline: futureDate(70),
        viewsCount: 0,
        skills: ['Figma', 'UI/UX', 'Communication', 'Agile'],
      },
    ];

    const createdJobs = [];
    for (const def of jobDefs) {
      const { skills, ...jobData } = def;
      const job = await prisma.job.create({ data: jobData });
      for (const skillName of skills) {
        const skillId = skillMap.get(skillName);
        if (skillId) {
          await prisma.jobSkill.create({
            data: { jobId: job.id, skillId, isRequired: true },
          });
        }
      }
      createdJobs.push(job);
    }

    // 8. Seed Applications
    const app1 = await prisma.application.create({
      data: {
        jobId: createdJobs[0].id,
        candidateId: cand1Id,
        resumeId: resume1.id,
        coverLetter: 'I am excited to apply for the Senior Full-Stack Engineer role. My experience with React, TypeScript, Node.js, and Prisma closely aligns with TechNova’s stack.',
        status: 'INTERVIEW_SCHEDULED',
        matchScore: 91,
        matchingDetails: JSON.stringify({
          provider: 'local',
          overallScore: 91,
          skillScore: 100,
          experienceScore: 90,
          keywordScore: 76,
        }),
      },
    });

    const app2 = await prisma.application.create({
      data: {
        jobId: createdJobs[1].id,
        candidateId: cand2Id,
        resumeId: resume2.id,
        coverLetter: 'I have shipped multiple production NLP and LLM services using Python, PyTorch, and FastAPI.',
        status: 'SHORTLISTED',
        matchScore: 94,
        matchingDetails: JSON.stringify({
          provider: 'local',
          overallScore: 94,
          skillScore: 100,
          experienceScore: 100,
          keywordScore: 78,
        }),
      },
    });

    await prisma.application.create({
      data: {
        jobId: createdJobs[2].id,
        candidateId: cand1Id,
        resumeId: resume1.id,
        coverLetter: 'I enjoy crafting responsive dashboards and accessible React components.',
        status: 'UNDER_REVIEW',
        matchScore: 86,
        matchingDetails: JSON.stringify({
          provider: 'local',
          overallScore: 86,
          skillScore: 90,
          experienceScore: 90,
          keywordScore: 72,
        }),
      },
    });

    const app4 = await prisma.application.create({
      data: {
        jobId: createdJobs[4].id,
        candidateId: cand3Id,
        resumeId: resume3.id,
        coverLetter: 'Over 5 years automating Kubernetes, Terraform, and AWS production clusters.',
        status: 'INTERVIEW_SCHEDULED',
        matchScore: 95,
        matchingDetails: JSON.stringify({
          provider: 'local',
          overallScore: 95,
          skillScore: 100,
          experienceScore: 100,
          keywordScore: 80,
        }),
      },
    });

    await prisma.application.create({
      data: {
        jobId: createdJobs[3].id,
        candidateId: cand3Id,
        resumeId: resume3.id,
        coverLetter: 'Excited about scaling Go microservices at CloudScale.',
        status: 'HIRED',
        matchScore: 92,
      },
    });

    await prisma.application.create({
      data: {
        jobId: createdJobs[5].id,
        candidateId: cand1Id,
        resumeId: resume1.id,
        status: 'REJECTED',
        matchScore: 78,
        recruiterNotes: 'Overqualified for internship role; encouraged to apply for Senior Full-Stack.',
      },
    });

    // 9. Saved Jobs
    await prisma.savedJob.create({ data: { candidateId: cand1Id, jobId: createdJobs[3].id } });
    await prisma.savedJob.create({ data: { candidateId: cand1Id, jobId: createdJobs[1].id } });
    await prisma.savedJob.create({ data: { candidateId: cand2Id, jobId: createdJobs[0].id } });

    // 10. Interviews
    await prisma.interview.create({
      data: {
        applicationId: app1.id,
        scheduledAt: futureDate(3),
        durationMins: 45,
        type: 'ONLINE',
        meetingLink: 'https://meet.google.com/smarthire-demo-tech',
        status: 'SCHEDULED',
        interviewer: 'Elena Rostova & Staff Engineer',
      },
    });

    await prisma.interview.create({
      data: {
        applicationId: app4.id,
        scheduledAt: futureDate(5),
        durationMins: 60,
        type: 'ONLINE',
        meetingLink: 'https://meet.google.com/smarthire-demo-sre',
        status: 'SCHEDULED',
        interviewer: 'David Kim & VP Infrastructure',
      },
    });

    await prisma.interview.create({
      data: {
        applicationId: app2.id,
        scheduledAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000),
        durationMins: 30,
        type: 'ONLINE',
        meetingLink: 'https://meet.google.com/smarthire-demo-screen',
        status: 'COMPLETED',
        interviewer: 'Elena Rostova',
        feedback: 'Strong communication and deep hands-on knowledge of LLM evaluation pipelines.',
        rating: 5,
      },
    });

    // 11. Notifications
    await prisma.notification.createMany({
      data: [
        {
          userId: cand1User.id,
          type: 'INTERVIEW',
          title: 'Interview Scheduled',
          message: 'Your online interview for Senior Full-Stack Engineer at TechNova Labs is scheduled in 3 days.',
          link: '/candidate/applications',
          isRead: false,
        },
        {
          userId: cand1User.id,
          type: 'STATUS_CHANGE',
          title: 'Application Under Review',
          message: 'Your application for Frontend Engineer at FinPulse Analytics is now under review.',
          link: '/candidate/applications',
          isRead: false,
        },
        {
          userId: cand1User.id,
          type: 'RECOMMENDATION',
          title: 'New High-Match Job',
          message: 'Based on your resume, you have a strong match for Senior Full-Stack Engineer roles.',
          link: '/jobs',
          isRead: true,
        },
        {
          userId: recruiter1User.id,
          type: 'APPLICATION',
          title: 'New Applicant Received',
          message: 'Alex Mercer applied for Senior Full-Stack Engineer (91% match score).',
          link: '/recruiter/applicants',
          isRead: false,
        },
        {
          userId: recruiter2User.id,
          type: 'APPLICATION',
          title: 'Strong Match Candidate',
          message: 'Marcus Johnson applied for DevOps & Site Reliability Engineer (95% match score).',
          link: '/recruiter/applicants',
          isRead: false,
        },
      ],
    });

    // 12. Audit logs
    await prisma.auditLog.createMany({
      data: [
        {
          userId: admin.id,
          action: 'SYSTEM_SEED',
          entityType: 'DATABASE',
          details: 'Initial SmartHire demonstration dataset created.',
        },
        {
          userId: recruiter1User.id,
          action: 'JOB_PUBLISHED',
          entityType: 'JOB',
          entityId: createdJobs[0].id,
          details: `Published job: ${createdJobs[0].title}`,
        },
      ],
    });

    // 13. Sample Job Views
    await prisma.jobView.createMany({
      data: [
        { jobId: createdJobs[0].id, userId: cand1User.id },
        { jobId: createdJobs[1].id, userId: cand2User.id },
        { jobId: createdJobs[4].id, userId: cand3User.id },
      ],
    });
  }

  console.log('Seed completed successfully!');
  console.log('Demo accounts:');
  console.log('  Admin:     admin@smarthire.dev / Admin@123');
  console.log('  Recruiter: recruiter@technova.dev / Recruiter@123');
  console.log('  Recruiter: recruiter@cloudscale.dev / Recruiter@123');
  console.log('  Candidate: alex@candidate.dev / Candidate@123');
  console.log('  Candidate: priya@candidate.dev / Candidate@123');
  console.log('  Candidate: marcus@candidate.dev / Candidate@123');
}

main()
  .catch((e) => {
    console.error('Seed failed:', e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
