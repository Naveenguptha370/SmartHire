export interface SkillDefinition {
  name: string;
  category: 'TECHNICAL' | 'SOFT' | 'TOOL' | 'DOMAIN';
  aliases?: string[];
}

export const SKILL_CATALOG: SkillDefinition[] = [
  { name: 'JavaScript', category: 'TECHNICAL', aliases: ['js', 'ecmascript'] },
  { name: 'TypeScript', category: 'TECHNICAL', aliases: ['ts'] },
  { name: 'React', category: 'TECHNICAL', aliases: ['reactjs', 'react.js'] },
  { name: 'Next.js', category: 'TECHNICAL', aliases: ['nextjs'] },
  { name: 'Vue.js', category: 'TECHNICAL', aliases: ['vue', 'vuejs'] },
  { name: 'Angular', category: 'TECHNICAL' },
  { name: 'Node.js', category: 'TECHNICAL', aliases: ['nodejs', 'node'] },
  { name: 'Express.js', category: 'TECHNICAL', aliases: ['express', 'expressjs'] },
  { name: 'Python', category: 'TECHNICAL' },
  { name: 'Django', category: 'TECHNICAL' },
  { name: 'FastAPI', category: 'TECHNICAL' },
  { name: 'Flask', category: 'TECHNICAL' },
  { name: 'Java', category: 'TECHNICAL' },
  { name: 'Spring Boot', category: 'TECHNICAL', aliases: ['springboot'] },
  { name: 'Go', category: 'TECHNICAL', aliases: ['golang'] },
  { name: 'Rust', category: 'TECHNICAL' },
  { name: 'C++', category: 'TECHNICAL' },
  { name: 'C#', category: 'TECHNICAL', aliases: ['.net', 'dotnet'] },
  { name: 'SQL', category: 'TECHNICAL' },
  { name: 'PostgreSQL', category: 'TECHNICAL', aliases: ['postgres'] },
  { name: 'MySQL', category: 'TECHNICAL' },
  { name: 'SQLite', category: 'TECHNICAL' },
  { name: 'MongoDB', category: 'TECHNICAL', aliases: ['mongo'] },
  { name: 'Redis', category: 'TECHNICAL' },
  { name: 'Prisma', category: 'TECHNICAL' },
  { name: 'GraphQL', category: 'TECHNICAL' },
  { name: 'REST API', category: 'TECHNICAL', aliases: ['rest', 'restful', 'rest apis'] },
  { name: 'HTML', category: 'TECHNICAL', aliases: ['html5'] },
  { name: 'CSS', category: 'TECHNICAL', aliases: ['css3'] },
  { name: 'Tailwind CSS', category: 'TECHNICAL', aliases: ['tailwind', 'tailwindcss'] },
  { name: 'Docker', category: 'TOOL' },
  { name: 'Kubernetes', category: 'TOOL', aliases: ['k8s'] },
  { name: 'AWS', category: 'TOOL', aliases: ['amazon web services'] },
  { name: 'Azure', category: 'TOOL' },
  { name: 'GCP', category: 'TOOL', aliases: ['google cloud'] },
  { name: 'CI/CD', category: 'TOOL', aliases: ['github actions', 'jenkins'] },
  { name: 'Git', category: 'TOOL', aliases: ['github', 'gitlab'] },
  { name: 'Linux', category: 'TOOL' },
  { name: 'Terraform', category: 'TOOL' },
  { name: 'Jest', category: 'TOOL' },
  { name: 'Vitest', category: 'TOOL' },
  { name: 'Cypress', category: 'TOOL' },
  { name: 'Playwright', category: 'TOOL' },
  { name: 'Figma', category: 'TOOL' },
  { name: 'Jira', category: 'TOOL' },
  { name: 'Machine Learning', category: 'DOMAIN', aliases: ['ml'] },
  { name: 'Deep Learning', category: 'DOMAIN' },
  { name: 'NLP', category: 'DOMAIN', aliases: ['natural language processing'] },
  { name: 'LLM', category: 'DOMAIN', aliases: ['generative ai', 'genai', 'large language models'] },
  { name: 'TensorFlow', category: 'TECHNICAL' },
  { name: 'PyTorch', category: 'TECHNICAL' },
  { name: 'Pandas', category: 'TECHNICAL' },
  { name: 'Data Analysis', category: 'DOMAIN', aliases: ['analytics', 'data analytics'] },
  { name: 'System Design', category: 'DOMAIN' },
  { name: 'Microservices', category: 'DOMAIN' },
  { name: 'Cybersecurity', category: 'DOMAIN', aliases: ['security', 'appsec'] },
  { name: 'Agile', category: 'DOMAIN', aliases: ['scrum'] },
  { name: 'DevOps', category: 'DOMAIN' },
  { name: 'UI/UX', category: 'DOMAIN', aliases: ['ux', 'ui design', 'user experience'] },
  { name: 'Product Management', category: 'DOMAIN' },
  { name: 'Communication', category: 'SOFT' },
  { name: 'Leadership', category: 'SOFT' },
  { name: 'Problem Solving', category: 'SOFT' },
  { name: 'Teamwork', category: 'SOFT', aliases: ['collaboration'] },
];

function escapeRegex(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

export function extractSkillsFromText(text: string): { name: string; category: string; confidence: number }[] {
  if (!text || !text.trim()) return [];
  const lower = text.toLowerCase();
  const found = new Map<string, { name: string; category: string; confidence: number }>();

  for (const skill of SKILL_CATALOG) {
    const terms = [skill.name, ...(skill.aliases || [])];
    let matchedCount = 0;

    for (const term of terms) {
      const normalized = term.toLowerCase();
      // Special handling for symbols like C++ / C#
      const pattern = /^[a-z0-9]/i.test(normalized) && /[a-z0-9]$/i.test(normalized)
        ? new RegExp(`\\b${escapeRegex(normalized)}\\b`, 'gi')
        : new RegExp(`(?:^|[\\s,;()/[\\]])${escapeRegex(normalized)}(?=$|[\\s,;()/[\\]])`, 'gi');

      const matches = lower.match(pattern);
      if (matches) {
        matchedCount += matches.length;
      }
    }

    if (matchedCount > 0) {
      const confidence = Math.min(1, 0.72 + Math.min(matchedCount, 4) * 0.07);
      found.set(skill.name.toLowerCase(), {
        name: skill.name,
        category: skill.category,
        confidence: Number(confidence.toFixed(2)),
      });
    }
  }

  return Array.from(found.values());
}

export function normalizeSkillName(name: string): { name: string; category: string } {
  const trimmed = name.trim();
  const lower = trimmed.toLowerCase();
  for (const skill of SKILL_CATALOG) {
    if (skill.name.toLowerCase() === lower || (skill.aliases || []).some((a) => a.toLowerCase() === lower)) {
      return { name: skill.name, category: skill.category };
    }
  }
  return { name: trimmed, category: 'TECHNICAL' };
}
