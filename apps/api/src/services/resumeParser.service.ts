import fs from 'fs';
import path from 'path';
import pdfParse from 'pdf-parse';
import mammoth from 'mammoth';

export interface ExtractedSkillResult {
  name: string;
  confidence: number;
}

export const KNOWN_SKILLS: Array<{ name: string; aliases: string[]; category: string }> = [
  { name: 'TypeScript', aliases: ['typescript', 'ts'], category: 'LANGUAGE' },
  { name: 'JavaScript', aliases: ['javascript', 'js', 'es6', 'ecmascript'], category: 'LANGUAGE' },
  { name: 'Python', aliases: ['python', 'py'], category: 'LANGUAGE' },
  { name: 'Java', aliases: ['java'], category: 'LANGUAGE' },
  { name: 'Go', aliases: ['golang'], category: 'LANGUAGE' },
  { name: 'SQL', aliases: ['sql', 'mysql', 't-sql'], category: 'DATABASE' },
  { name: 'React', aliases: ['react', 'react.js', 'reactjs'], category: 'FRONTEND' },
  { name: 'Next.js', aliases: ['next.js', 'nextjs'], category: 'FRONTEND' },
  { name: 'Tailwind CSS', aliases: ['tailwind', 'tailwind css', 'tailwindcss'], category: 'FRONTEND' },
  { name: 'HTML', aliases: ['html', 'html5'], category: 'FRONTEND' },
  { name: 'CSS', aliases: ['css', 'css3'], category: 'FRONTEND' },
  { name: 'Node.js', aliases: ['node.js', 'nodejs', 'node'], category: 'BACKEND' },
  { name: 'Express.js', aliases: ['express', 'express.js', 'expressjs'], category: 'BACKEND' },
  { name: 'REST API', aliases: ['rest api', 'rest apis', 'restful', 'rest'], category: 'BACKEND' },
  { name: 'GraphQL', aliases: ['graphql'], category: 'BACKEND' },
  { name: 'PostgreSQL', aliases: ['postgresql', 'postgres'], category: 'DATABASE' },
  { name: 'SQLite', aliases: ['sqlite'], category: 'DATABASE' },
  { name: 'MongoDB', aliases: ['mongodb', 'mongo'], category: 'DATABASE' },
  { name: 'Prisma', aliases: ['prisma', 'prisma orm'], category: 'DATABASE' },
  { name: 'Redis', aliases: ['redis'], category: 'DATABASE' },
  { name: 'Docker', aliases: ['docker', 'containerization'], category: 'DEVOPS' },
  { name: 'Kubernetes', aliases: ['kubernetes', 'k8s'], category: 'DEVOPS' },
  { name: 'AWS', aliases: ['aws', 'amazon web services'], category: 'CLOUD' },
  { name: 'Git', aliases: ['git', 'github', 'gitlab'], category: 'TOOLS' },
  { name: 'CI/CD', aliases: ['ci/cd', 'cicd', 'github actions', 'jenkins'], category: 'DEVOPS' },
  { name: 'Machine Learning', aliases: ['machine learning', 'ml', 'scikit-learn'], category: 'AI' },
  { name: 'PyTorch', aliases: ['pytorch'], category: 'AI' },
  { name: 'NLP', aliases: ['nlp', 'natural language processing'], category: 'AI' },
  { name: 'Data Analysis', aliases: ['data analysis', 'analytics', 'data analytics'], category: 'DATA' },
  { name: 'Pandas', aliases: ['pandas'], category: 'DATA' },
  { name: 'System Design', aliases: ['system design', 'distributed systems', 'architecture'], category: 'ARCHITECTURE' },
  { name: 'Agile', aliases: ['agile', 'scrum', 'kanban'], category: 'SOFT_SKILL' },
  { name: 'Communication', aliases: ['communication', 'collaboration', 'presentation'], category: 'SOFT_SKILL' },
  { name: 'Figma', aliases: ['figma', 'ui/ux'], category: 'DESIGN' },
  { name: 'Testing', aliases: ['testing', 'unit testing', 'integration testing', 'qa', 'jest', 'supertest'], category: 'QA' },
  { name: 'Vitest', aliases: ['vitest'], category: 'QA' },
];

export async function extractTextFromFile(filePath: string, mimeType: string): Promise<string> {
  const ext = path.extname(filePath).toLowerCase();

  if (ext === '.txt' || mimeType === 'text/plain') {
    return fs.readFileSync(filePath, 'utf-8').trim();
  }

  if (ext === '.pdf' || mimeType === 'application/pdf') {
    const buffer = fs.readFileSync(filePath);
    const data = await pdfParse(buffer);
    return (data.text || '').replace(/\s+/g, ' ').trim();
  }

  if (
    ext === '.docx' ||
    mimeType === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
  ) {
    const result = await mammoth.extractRawText({ path: filePath });
    return (result.value || '').replace(/\s+/g, ' ').trim();
  }

  throw new Error(`Unsupported file type: ${ext || mimeType}`);
}

function escapeRegex(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

export function extractSkillsFromText(text: string): ExtractedSkillResult[] {
  const normalized = text.toLowerCase();
  const found: ExtractedSkillResult[] = [];

  for (const skill of KNOWN_SKILLS) {
    let bestConfidence = 0;
    for (const alias of skill.aliases) {
      const pattern = new RegExp(`(^|[^a-z0-9])${escapeRegex(alias)}([^a-z0-9]|$)`, 'gi');
      const matches = normalized.match(pattern);
      if (matches && matches.length > 0) {
        const confidence = Math.min(1, 0.8 + (matches.length - 1) * 0.05);
        if (confidence > bestConfidence) {
          bestConfidence = confidence;
        }
      }
    }
    if (bestConfidence > 0) {
      found.push({ name: skill.name, confidence: Number(bestConfidence.toFixed(2)) });
    }
  }

  return found.sort((a, b) => b.confidence - a.confidence);
}

export function extractYearsExperience(text: string): number {
  const patterns = [
    /(\d{1,2})\s*\+?\s*years?\s+(?:of\s+)?experience/gi,
    /experience\s*[:\-]?\s*(\d{1,2})\s*\+?\s*years?/gi,
  ];
  let maxYears = 0;
  for (const pattern of patterns) {
    let match: RegExpExecArray | null;
    while ((match = pattern.exec(text)) !== null) {
      const yrs = Number(match[1]);
      if (Number.isFinite(yrs) && yrs >= 0 && yrs <= 40) {
        maxYears = Math.max(maxYears, yrs);
      }
    }
  }
  return maxYears;
}

export function extractKeywords(text: string, limit = 20): string[] {
  const stopWords = new Set([
    'the', 'and', 'for', 'with', 'that', 'this', 'from', 'have', 'will', 'your', 'are', 'you',
    'our', 'their', 'about', 'into', 'more', 'other', 'such', 'when', 'where', 'which', 'while',
    'years', 'year', 'experience', 'work', 'working', 'team', 'teams', 'strong', 'skills', 'skill',
    'ability', 'role', 'position', 'using', 'build', 'building', 'including', 'within', 'across',
    'software', 'engineer', 'engineering',
  ]);

  const counts = new Map<string, number>();
  const words = text.toLowerCase().match(/[a-z][a-z0-9+#.-]{2,}/g) || [];
  for (const w of words) {
    const clean = w.replace(/^[.-]+|[.-]+$/g, '');
    if (clean.length < 3 || stopWords.has(clean)) continue;
    counts.set(clean, (counts.get(clean) || 0) + 1);
  }

  return [...counts.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, limit)
    .map(([word]) => word);
}
